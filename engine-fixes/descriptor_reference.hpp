// CPU-only reference parser for the shared native descriptor grammar.
// Integrate with real path/digest/finite/shape/site-capacity checks BEFORE loading.
#pragma once
#include <charconv>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
#include <cctype>

namespace selfedit_descriptor {
struct Row {
    int layer = -1, rank = 1, mode = 0;
    bool preserve_norm = false;
    std::string left, right, site, gate, tau;
};
inline bool integer_like(const std::string& x) {
    if (x.empty()) return false;
    size_t i = x[0]=='-' || x[0]=='+' ? 1 : 0;
    if (i==x.size()) return false;
    for (;i<x.size();++i) if (!std::isdigit(static_cast<unsigned char>(x[i]))) return false;
    return true;
}
inline int exact_int(const std::string& x) {
    int n = 0;
    auto z = std::from_chars(x.data(), x.data()+x.size(), n);
    if (z.ec != std::errc{} || z.ptr != x.data()+x.size()) throw std::invalid_argument("invalid integer: "+x);
    return n;
}
inline int parse_mode(const std::string& x) {
    if(x=="always"||x=="0") return 0;
    if(x=="relu_cos"||x=="1") return 1;
    if(x=="step"||x=="2") return 2;
    throw std::invalid_argument("invalid gate mode: "+x);
}
inline bool parse_norm(const std::string& x) {
    if(x=="0") return false;
    if(x=="1") return true;
    throw std::invalid_argument("norm must be 0 or 1");
}
inline void validate_site(const std::string& s) {
    if(s!="attn_output" && s!="ssm_out" && s!="qsa_value" && s!="ffn_down_shexp" && s!="moe_router_logits")
        throw std::invalid_argument("unknown site: "+s);
}
// Caller supplies the correct legacy default site from actual model geometry.
// max_layers is an exclusive upper bound, max_rank a parser-wide upper bound.
// Check actual (layer,site) capability and capacity separately before any indexing.
inline Row parse(const std::string& line,const std::string& default_site,int max_layers,int max_rank=64) {
    std::istringstream input(line);
    std::vector<std::string> w;
    for(std::string s;input>>s;) w.push_back(s);
    if(w.size()<3) throw std::invalid_argument("short row");
    Row r; r.layer=exact_int(w[0]); r.site=default_site;
    if(r.layer<0 || r.layer>=max_layers) throw std::invalid_argument("layer bounds");
    size_t i=1;
    if(integer_like(w[i])) r.rank=exact_int(w[i++]);
    if(r.rank<1 || r.rank>max_rank || w.size()-i<2) throw std::invalid_argument("rank/paths");
    r.left=w[i++];r.right=w[i++];
    // Legacy positional gate/tau/mode/[norm]/[site=...] only when the first tail token is not keyed.
    if(i<w.size() && w[i].find('=')==std::string::npos) {
        if(w.size()-i<3) throw std::invalid_argument("incomplete positional gate fields");
        r.gate=w[i++];r.tau=w[i++];r.mode=parse_mode(w[i++]);
        if(i<w.size() && w[i].find('=')==std::string::npos) r.preserve_norm=parse_norm(w[i++]);
        if(i<w.size()) {
            if(w.size()-i!=1 || w[i].rfind("site=",0)!=0) throw std::invalid_argument("unexpected legacy tail");
            r.site=w[i++].substr(5);
        }
    } else {
        // Canonical key=value grammar; accepts old trailing site=... as a special case.
        std::unordered_set<std::string> seen;
        for(;i<w.size();++i) {
            const auto eq=w[i].find('=');
            if(eq==std::string::npos || eq==0 || eq+1==w[i].size()) throw std::invalid_argument("invalid key=value");
            auto k=w[i].substr(0,eq), v=w[i].substr(eq+1);
            if(!seen.insert(k).second) throw std::invalid_argument("duplicate key: "+k);
            if(k=="site") r.site=v;
            else if(k=="mode") r.mode=parse_mode(v);
            else if(k=="norm") r.preserve_norm=parse_norm(v);
            else if(k=="gate") r.gate=v;
            else if(k=="tau") r.tau=v;
            else throw std::invalid_argument("unknown key: "+k);
        }
        if((!r.gate.empty() || !r.tau.empty()) && !seen.count("mode")) throw std::invalid_argument("gate fields require explicit mode");
    }
    validate_site(r.site);
    if(r.gate.empty()!=r.tau.empty()) throw std::invalid_argument("gate/tau pair required");
    if(r.mode!=0 && r.gate.empty()) throw std::invalid_argument("gated mode requires gate and tau");
    return r;
}
} // namespace selfedit_descriptor
