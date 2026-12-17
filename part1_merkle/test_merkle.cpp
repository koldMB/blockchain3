#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include "bitcoin_mode/btc_merkle.h"

using V = std::vector<std::string>;
static int failed = 0;

static void check(bool ok, const std::string& name) {
    std::cout << (ok ? "OK   " : "FAIL ") << name << '\n';
    if (!ok) ++failed;
}

static void rejects(const V& v, const std::string& name) {
    try { btc::merkle_root(v); check(false, name); }
    catch (const std::invalid_argument&) { check(true, name); }
}

int main() {
    const V t = {
        "8c14f0db3df150123e6f3dbbf30f8b955a8249b62ac1d1ff16284aefa3d06d87",
        "fff2525b8931402dd09222c50775608f75787bd2b87e56995a7bdd30f79702c4",
        "6359f0868171b1d194cbee1af2f16ea598ae8fad666d9b012c8ed2b79a236ec4",
        "e9a66845e05d5abc0ad04ec80f774a7e585c6e8db975962d069a522137b80c1d",
        std::string(64, '1')};
    const auto first = [&](size_t n) { return V(t.begin(), t.begin() + n); };

    check(btc::merkle_root(first(1)) == t[0], "1 leaf");
    check(btc::merkle_root(first(2)) ==
          "ccdafb73d8dcd0173d5d5c3c9a0770d0b3953db889dab99ef05b1907518cb815", "2 leaves");
    check(btc::merkle_root(first(3)) ==
          "fa435470825de273081dcc706b25514c936fa6dc80ab965ce6970d68ddd0b553", "3 leaves");
    const std::string block =
        "f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766";
    check(btc::merkle_root(first(4)) == block, "block 100000");
    check(btc::merkle_root(first(5)) ==
          "aaa5e4e745f2daebec312d91c5ac754578e04cc5949c0a3b13fa4b1fce8034d0", "5 leaves");

    V swapped = first(4); std::swap(swapped[1], swapped[2]);
    check(btc::merkle_root(swapped) != block, "swapped leaves");

    V changed = first(4); changed[0].back() = '6';
    check(btc::merkle_root(changed) != block, "changed leaf");

    V rev = first(4);
    for (auto& id : rev) { std::string r; for (int i = 62; i >= 0; i -= 2) r += id.substr(i, 2); id = r; }
    check(btc::merkle_root(rev) != block, "wrong byte order");

    V dup = first(3); dup.push_back(t[2]);
    check(btc::merkle_root(dup) == btc::merkle_root(first(3)), "[a,b,c] == [a,b,c,c]");

    rejects({}, "empty rejected");
    rejects({t[0].substr(1)}, "63 chars rejected");
    rejects({t[0] + "00"}, "66 chars rejected");
    rejects({std::string(64, 'z')}, "non-hex rejected");

    std::cout << (failed ? "FAILED: " + std::to_string(failed) : "All tests passed") << '\n';
    return failed ? 1 : 0;
}