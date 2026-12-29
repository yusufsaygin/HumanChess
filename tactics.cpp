// Stream mainlines with candidate multi-mate plies, emit only decisions.
#include "chess.hpp"
#include <iostream>
#include <sstream>
#include <set>
using namespace chess;
int main(){
    std::string line;
    while(std::getline(std::cin,line)){
        std::istringstream in(line);
        std::ostringstream out;
        std::set<int> targets;
        int i, ply=0;
        while(in>>i && i>=0) targets.insert(i);
        Board b;
        std::string san;
        try {
            while(in>>san){
                auto played=uci::parseSan(b,san);
                Movelist legal;
                movegen::legalmoves(legal,b);
                if(legal.size()>1){
                    std::string mate;
                    int checks=0;
                    for(auto m:legal){
                        b.makeMove(m);
                        if(b.inCheck()){
                            ++checks;
                            if(!movegen::anylegalmoves(b)) mate+=uci::moveToUci(m)+",";
                        }
                        b.unmakeMove(m);
                    }
                    if(!mate.empty() || targets.count(ply))
                        out<<ply<<"|"<<b.getFen()<<"|"<<uci::moveToUci(played)<<"|"<<mate<<"|"<<legal.size()<<"|"<<checks<<";";
                }
                b.makeMove(played);
                ++ply;
            }
            std::cout<<out.str()<<"\n";
        } catch(const std::exception&){std::cout<<"error\n";}
    }
}
