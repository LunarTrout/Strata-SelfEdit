#include "descriptor_reference.hpp"
#include <cassert>
#include <iostream>
using namespace selfedit_descriptor;
int main() {
    int checks=0;
    auto a=parse("23 left right","attn_output",40); assert(a.rank==1 && a.mode==0 && !a.preserve_norm); ++checks;
    a=parse("22 4 left right","ssm_out",40); assert(a.site=="ssm_out"&&a.rank==4); ++checks;
    a=parse("23 2 left right site=qsa_value","attn_output",40); assert(a.site=="qsa_value"&&a.gate.empty()); ++checks;
    a=parse("23 2 left right gate tau 1 1 site=attn_output","ssm_out",40); assert(a.mode==1&&a.preserve_norm&&a.site=="attn_output"); ++checks;
    a=parse("23 2 left right site=qsa_value mode=step gate=gate tau=tau norm=0","attn_output",40); assert(a.mode==2&&a.site=="qsa_value"&&!a.preserve_norm); ++checks;
    a=parse("23 1 left right site=ffn_down_shexp mode=always norm=1","attn_output",40); assert(a.mode==0&&a.preserve_norm&&a.gate.empty()); ++checks;
    for(const char* x : {"-1 1 a b", "40 1 a b", "23 -1 a b", "23 0 a b", "23 65 a b", "23 1 a b mode=step", "23 1 a b site=unknown", "23 1 a b mode=step mode=always", "23 1 a b norm=2", "23 1 a b gate=g tau=t", "23 1 a b g t nonsense", "23 1 a b g t step 1 junk", "23 1 a b mode=always gate=g", "23 1 a b unknown=1", "23 1 a b site="}) {
        bool caught=false;try { (void)parse(x,"attn_output",40); } catch(const std::invalid_argument&) { caught=true; }
        assert(caught);++checks;
    }
    std::cout << "descriptor reference: " << checks << " checks PASS\n";
}
