#pragma once
#include <string>
#include <vector>

namespace btc {
std::string merkle_root(const std::vector<std::string>& txids);
}