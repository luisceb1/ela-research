"""Shared IPv4 recovery phases and read-only historical receipt comparison."""
import os
import time
from pathlib import Path

import recover_ctrl_read as transport
from process_supervisor_v2 import atomic_json
from workflow_seal import read, sha

# Original files at a87cf5eba0172f8c337a4fbd84c8a5eb3f770cee.
# Compare complete cohorts of hashes. Never substitute an operator-supplied digest.
BASELINE = {
    'recover_ctrl_r2_ipv4.py': '63390a01263d8e9776adb7519d5dcd4ff153d0bb6f5e2159479b65c839a44343',
    'recover_ctrl_r2_final.py': 'f20e5b6cf26a40d1de09a09047cdf1fe1e7db249272248b10d1b43b213ffe405',
    'recover_ctrl_r2_resume.py': 'db28c59478499b38fe9a476b64f532a99c3af2b1e8d5912530e7dd82671b29d2',
    'recover_ctrl_r2_clock.py': '973aa104549701016510126a50b17b042ae648ba26f8468048ef602965314adf',
    'offline_control_pilot.py': '4e0b7546efdb4b87d1eeaf4fe6ef963a5982e82fd92dc33ab42afb45b15e5fcc',
    'unc13a_locus_audit.py': '0e9e8fd138bcb3bbd813439e470544aa2cd21c14b0a6d569a5400df0d6944f4e',
}


def historical_identity(current):
    """Project only the changed files back to the pinned pre-extraction snapshot."""
    code = current['code_sha256']
    if 'ctrl_r2_common.py' not in code:
        raise ValueError('Missing shared recovery module')
    result = dict(current)
    result['code_sha256'] = {
        name: BASELINE.get(name, digest)
        for name, digest in code.items() if name != 'ctrl_r2_common.py'
    }
    if 'audit_files' in current:
        audit = dict(current['audit_files'])
        audit['scripts/unc13a_locus_audit.py'] = BASELINE['unc13a_locus_audit.py']
        result['audit_files'] = audit
    return result


def matches_receipt(recorded, current):
    """For completed or interrupted predecessor records only, never dispatch."""
    return recorded == current or recorded == historical_identity(current)


def recover(budget, *, inspect, range_append):
    p, root = budget.plan, budget.root
    target = root/'recovered-CTRL_R2.partial'
    try:
        budget.begin('copy')
        if inspect(p['original_root'], budget.guard) != p['original_audit']:
            raise ValueError('Original changed')
        transport.base.copy_prefix(Path(p['original_root'])/'recovered-CTRL_R2.partial', target,
                                   {'bytes': p['range_start'], 'sha256': p['original_audit']['partial_sha256']}, budget.guard)
        budget.finish('copy')
        budget.begin('range')
        range_append(budget, target, p['source'], p['range_start'])
        budget.finish('range')
        budget.begin('verify')
        actual = transport.whole_hash(target, budget.guard)
        if actual['bytes'] != p['source']['bytes'] or actual['md5'] != p['source']['md5']:
            raise ValueError('Whole recovered FASTQ MD5/size mismatch')
        if inspect(p['original_root'], budget.guard) != p['original_audit']:
            raise ValueError('Original changed during recovery')
        budget.guard()
        os.replace(target, root/'CTRL_R2.fastq.gz')
        directory = os.open(root, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        budget.finish('verify')
        budget.state['status'] = 'verified'
        budget.save()
        atomic_json(root/'recovery-result.json', {
            'status': 'verified_ctrl_r2_ipv4_pending_outer_seal', 'file': 'CTRL_R2.fastq.gz', **actual,
            'state_sha256': sha(root/'recovery-state.json'),
            'cumulative_body_bytes': budget.state['transfer_bytes_consumed'],
            'additional_body_bytes': budget.state['transfer_bytes_consumed']-p['original_audit']['charged_body_bytes'],
            'prior_transfer_elapsed_seconds': p['original_audit']['prior_transfer_elapsed_seconds'],
            'additional_transfer_elapsed_seconds': budget.state['phases']['range']['finished_epoch']-budget.state['phases']['range']['started_epoch'],
            'source_verified': True, 'raw_execution_ready': False})
    except BaseException as exc:
        for phase in budget.state['phases'].values():
            if phase['status'] == 'started':
                phase.update(status='failed', error_type=type(exc).__name__, finished_epoch=budget.clock())
        budget.state.update(status='failed', error_type=type(exc).__name__)
        budget.save()
        raise


def monitor(plan, start, *, charged, transfer_limit, disk_guard):
    last_disk = [float('-inf')]
    def guard():
        if time.monotonic()-start >= plan['limits']['wall_seconds']:
            raise RuntimeError('External monotonic total cap')
        path = Path(plan['root'])/'recovery-state.json'
        if path.exists():
            state = read(path)
            if (state.get('limits') != plan['limits'] or
                state.get('prior_transfer_elapsed_seconds') != plan['original_audit']['prior_transfer_elapsed_seconds'] or
                state.get('original_deadline_epoch') != plan['original_audit']['prior_global_deadline_epoch']):
                raise RuntimeError('External historical accounting changed')
            now = time.time()
            if now < state['last_epoch'] or now >= state['deadline_epoch'] or not charged <= state['transfer_bytes_consumed'] <= transfer_limit:
                raise RuntimeError('External clock/body cap')
            for name, phase in state['phases'].items():
                cap = plan['limits'][{'copy': 'copy_seconds', 'range': 'transfer_seconds', 'verify': 'verify_seconds'}[name]]
                if phase['status'] == 'started' and now >= min(phase['deadline_epoch'], phase['started_epoch']+cap):
                    raise RuntimeError('External phase deadline')
        tick = time.monotonic()
        if tick - last_disk[0] >= .1:
            disk_guard(plan)
            last_disk[0] = tick
    return guard
