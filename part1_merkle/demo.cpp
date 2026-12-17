#include <exception>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include "a2/merkle.h"
#include "bitcoin_mode/btc_merkle.h"

int main(int argc, char** argv) {
    std::vector<std::string> ids = {
        "8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
        "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
        "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
        "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d"};
    try {
        if (argc > 1) {
            std::ifstream in(argv[1]);
            if (!in) { std::cerr << "cannot open " << argv[1] << '\n'; return 1; }
            ids.clear();
            for (std::string s; in >> s;) ids.push_back(s);
        }
        std::cout << "leaves:            " << ids.size() << '\n'
                  << "Bitcoin SHA256d:   " << btc::merkle_root(ids) << '\n'
                  << "2nd-assignment:    " << bc::merkle_root(ids) << '\n';
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
}