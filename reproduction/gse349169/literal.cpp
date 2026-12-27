#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>

int main(int argc, char **argv) {
    assert(argc == 3);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string read, direct(argv[1]), reverse(argv[2]);
    assert(direct.size() == 32 && reverse.size() == 32);
    long long n = 0;
    while (std::getline(std::cin, read)) {
        ++n;
        if (read.size() != 202) return 2;
        bool found = false;
        for (auto start : {0, 101}) {
            auto mate = read.substr(start, 101);
            if (mate.find(direct) != std::string::npos ||
                mate.find(reverse) != std::string::npos) found = true;
        }
        if (found) std::cout << n << '\n';
    }
    std::cout << "total " << n << '\n';
    return 0;
}
