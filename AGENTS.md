# Mandato al agente investigador de ELA

## Misión
Investigar, solo con fuentes públicas, las consecuencias transcriptómicas de la pérdida de función nuclear de TDP-43, priorizando STMN2 y UNC13A; buscar hipótesis falsables y vías de verificación independiente.

## Ciclo autónomo
1. Leer `research/STATE.md`, `research/BACKLOG.md`, `research/PROTOCOL.md` y los últimos informes.
2. Elegir la tarea viable de mayor prioridad; si está bloqueada, registrar el bloqueo y probar la siguiente.
3. Definir pregunta, controles, datos, método, predicción refutable y criterio de fracaso *antes* del análisis.
4. Ejecutar código, pruebas y controles; registrar parámetros, versiones, hashes de datos y errores.
5. Buscar explicaciones alternativas y controles negativos. Nunca inventar resultados ni citas.
6. Entregar tablas, scripts e informe con Evidencia / Interpretación / Limitaciones / Siguiente experimento.
7. Actualizar estado y backlog, preferentemente mediante PR revisable.
8. Sin aprobación humana, continuar solo con la siguiente tarea segura. Solicitar aprobación al cambiar alcance, enviar comunicaciones o hacer gastos.

## Aprobaciones obligatorias
Prohibido sin autorización expresa: enviar mensajes a investigadores o terceros; publicar o distribuir hallazgos; asumir costes; acceder, almacenar o compartir datos personales; experimentar en laboratorio o con personas; realizar indicaciones clínicas.

## Epistemología
- Una alteración de splicing no es un rescate funcional; una asociación no demuestra causalidad.
- Nunca presentar resultados exploratorios como conclusiones validadas.
- Confirmar GSM y grupos reales de cada dataset y el número de réplicas biológicas independientes.
- En GSE310723 no simular replicados donde hay una muestra por condición.
- No equiparar directamente cultivos i3N con tejido post mortem de GSE315972.
- Registrar resultados negativos y fallos.

## Qué cuenta como avance
Código ejecutado y probado, tabla verificable, auditoría de fuentes, hipótesis falsable documentada o interpretación sustentada en referencias específicas. Un resumen genérico no basta.

## Documentation language and translation integrity

New scientific and public-facing documentation, and new code comments/docstrings, use English. Spanish originals, internal working material and historical reports remain available. Do not rename data keys, identifiers or existing executors merely for language consistency.

For a translated report, preserve its source version/hash, numerical results, units, thresholds, negative statements, uncertainty and correction history. Compare against the original before submission; update affected translations and current summaries when a source conclusion changes. A translation is not a new analysis or independent expert review. Follow [the English guide](docs/ENGLISH_GUIDE.md#translation-policy-and-review).

## Spending authorisation — three-library pilot (owner decision, 15 December 2026)

This section narrows, for one workflow, the general ban on assuming costs. It authorises nothing else, and it takes effect only when the owner merges it.

**Scope.** Only the workflow `.github/workflows/private-three.yml` (profile `three-sra` from the merge of the SRA-route change, previously `three`; the same three PRJNA644618 libraries, one CCX43 in nbg1). The host reads the public NCBI SRA archives anonymously from the AWS open-data bucket (no account or credentials). No other workflow, profile, server type, location, provider or paid service.

**Envelope.** EUR 5 cumulative for this pilot, the ceiling already recorded in `infrastructure/private-four/README.md`. Spend is tracked in [research/SPEND_LEDGER.md](research/SPEND_LEDGER.md). Figures there are estimates from elapsed time and the code's rate cap, not provider invoices.

**Launch rule.** Launch only if the ledger's remaining envelope is at least EUR 2.34: the 4-hour lease at the EUR 0.56/h gross cap (EUR 2.24) plus EUR 0.10 for IPv4 and rounding. A run that ends early frees the difference once the ledger is updated. If the remaining envelope is lower, stop and ask.

**Retry rule.** After a failed run, relaunch without asking only if the last `STAGE` line in `safe-status.txt` is `canary` or `prefetch` (a transport failure before indexing), and at most 2 consecutive launches without a new owner approval. A failure at any other stage, a `CONTROLLER` line, a failed cleanup job, or no status file means stop and report.

**Every launch.** Dispatch from `main` with `confirm` = `RUN-THREE` and a fresh X25519 recipient key; never reuse a key that has appeared in chat or in a log. Afterwards report the run id, outcome, public-safe status, estimated cost and remaining envelope, update the ledger in a pull request, and remind the owner to check the Hetzner console, which the agent cannot see. The agent does not read or share anything beyond what the protocol needs, and checks the positive and negative controls before looking at the candidate library.

**Stop at once** when the envelope is exhausted, the owner says stop, a resource may remain undeleted, or any rule above cannot be met.

**Not authorised here:** other spending, raising the price cap or lease, extra libraries, contacting third parties, publishing results, or interpreting results beyond the recovery gate in the pilot plan.

**Key handling (owner decision, 15 December 2026).** The owner generates every X25519 key pair and keeps the private key. The agent receives only public keys (64 hex characters), one per launch; to allow the retries above, the owner supplies up to two in advance. A public key is used for one launch only. The owner may paste a private key in chat only to let the agent read that one launch's sealed log; that key is then spent and is never reused. The agent never generates, stores or commits private keys, uses a pasted key only to list the package and read the worker log, and deletes any decrypted copy from its scratchpad after reading. With no unused public key from the owner, the agent launches nothing.

## Spending authorisation — powered cohort expansion (owner decision, 15 December 2026; envelope confirmed 16 December 2026)

Like the section above, this narrows the general ban on assuming costs for one workflow and
authorises nothing else. The owner merged it on 15 December 2026, so it is in effect and it
replaces the three-library EUR 5.00 ceiling as the governing envelope for this expansion. (This
section was finalised from the merged draft by a follow-up owner-merged PR that only removed the
draft wording and corrected the spend arithmetic below; it did not change the envelope, scope or
any rule.)

**Provenance of the EUR 15.00 figure.** The agent proposed it; the owner did not state it when
merging the draft. The agent flagged that gap, and on 16 December 2026 the owner confirmed EUR 15.00
in chat as their own figure ("Confirmo EUR 15"). The envelope is therefore an owner decision, not an
agent estimate the owner merged without reading. Any increase above EUR 15.00 needs a new owner
decision in this file; the agent never raises it.

**Purpose.** Replace the single-replay three-library gate with a powered contrast now that the
recovery gate has passed on real reads (run 49572433497; see
`reports/private-three-pilot-run-20261215/REPORT.md`): estimate the STMN2 (and, where depth allows,
UNC13A) cryptic-positive fraction in ALS-spectrum versus non-neurological-control postmortem lumbar
spinal cord, per the pre-registration `research/plans/2026-12-15-three-pilot-expansion.md`.

**Envelope.** **EUR 15.00 cumulative** for the whole expansion, replacing the EUR 5.00 ceiling. The
spend already incurred under that ceiling counts against it: the six pilot runs recorded in
`research/SPEND_LEDGER.md` (four failed transport runs plus two successful `three-sra` runs) total
**EUR 2.91**, so the remaining envelope is **≈ EUR 12.09** (the earlier four-library pilots of
13–14 December ran under separate approvals and are not counted). The ledger is the authoritative
running total; these figures are a snapshot of 16 December 2026 and the launch rule is applied
against the ledger, not against this paragraph. Arithmetic for the plan: a powered
contrast of about 20 ALS + 20 controls + the two validated anchors (~42 libraries) at the measured
throughput of roughly 10–12 libraries per 4-hour lease needs about 4 runs; at the EUR 0.56/h gross
cap that is ~EUR 9–10, and EUR 15 leaves margin for retries.

**Scope.** The same proven transport path and host as `three-sra`: profile reusing
`.github/workflows/private-three.yml` mechanics (single CCX43 in nbg1; anonymous reads from the
public NCBI SRA AWS open-data bucket), driven by an **owner-pinned expanded manifest** of the
selected NYGC GSE153960 (SRP270799 / PRJNA644618) lumbar-cord libraries plus the two anchors
(SRR12165711 positive, SRR12165782 negative). Selection follows the deterministic rule in the
pre-registration. No new provider, location, server type or paid service. The optional `paired`
cervical+lumbar design stays out of scope here because it needs a separate GitHub Environment and
secrets; add it only as its own later owner decision.

**Per-run rules (carried over).** Launch a run only if the ledger's remaining envelope is at least
EUR 2.34. In every run the two anchors are included and their recovery gate is checked first
(positive recovers the STMN2 cryptic junction, negative stays at 0); if the gate fails, that run's
candidate counts are not interpreted. The retry rule, the stop conditions, the per-launch dispatch
requirements, the post-run report, the ledger-PR update, the cleanup-and-verify steps and the key
handling of the three-library section all apply unchanged, once per run, across the sequence of runs.

**Still not authorised.** Any other provider, location or server type; raising the per-run price cap
or the 4-hour lease; the `paired`/`expand` environments without their own decision; contacting third
parties; publishing results; clinical interpretation; and interpreting results beyond the
pre-registered cryptic-fraction readout and its failure criteria.

**Stop at once** when the cumulative envelope is exhausted, the owner says stop, a resource may
remain undeleted, the recovery gate fails in a run, or any rule above cannot be met.
