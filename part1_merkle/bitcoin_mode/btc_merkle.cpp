#include "btc_merkle.h"
#include <bitcoin/system.hpp>
#include <stdexcept>

namespace btc {

namespace ls = libbitcoin;

std::string merkle_root(const std::vector<std::string>& txids) {
    if (txids.empty()) throw std::invalid_argument("empty txid list");

    ls::hash_list level;
    level.reserve(txids.size());
    for (const auto& id : txids) {
        ls::hash_digest h;
        if (!ls::decode_hash(h, id))
            throw std::invalid_argument("bad txid: " + id);
        level.push_back(h);
    }

    while (level.size() > 1) {
        if (level.size() % 2 != 0) level.push_back(level.back());
        ls::hash_list next;
        next.reserve(level.size() / 2);
        for (size_t i = 0; i < level.size(); i += 2) {
            ls::data_chunk pair(level[i].begin(), level[i].end());
            pair.insert(pair.end(), level[i + 1].begin(), level[i + 1].end());
            next.push_back(ls::bitcoin_hash(pair));
        }
        level.swap(next);
    }
    return ls::encode_hash(level.front());
}

}