// Pre-screen for forcing checks only. Actual labels come from Stockfish.
#include "chess.hpp"
#include <iostream>
#include <sstream>
using namespace chess;

bool forcing(Board &b,int depth,int &budget){
    if(--budget<0)return false;
    Movelist moves;
    movegen::legalmoves(moves,b);
    for(auto m:moves){
        if(b.givesCheck(m)==CheckType::NO_CHECK)continue;
        b.makeMove(m);
        Movelist replies;
        movegen::legalmoves(replies,b);
        bool wins=replies.empty();
        if(depth>1 && !wins){
            wins=true;
            for(auto reply:replies){
                b.makeMove(reply);
                wins=forcing(b,depth-1,budget);
                b.unmakeMove(reply);
                if(!wins)break;
            }
        }
        b.unmakeMove(m);
        if(wins || budget<0)return wins;
    }
    return false;
}
int main(){
    std::string line;
    while(std::getline(std::cin,line)){
        std::istringstream in(line);
        std::ostringstream out;
        int dummy,ply=0;
        in>>dummy>>dummy;
        Board b;
        std::string san;
        try {
            while(in>>san){
                auto played=uci::parseSan(b,san);
                Movelist legal;
                movegen::legalmoves(legal,b);
                if(legal.size()>1){
                    int checks=0;
                    bool mate=false;
                    for(auto m:legal){
                        if(b.givesCheck(m)==CheckType::NO_CHECK)continue;
                        b.makeMove(m);
                        ++checks;
                        if(!movegen::anylegalmoves(b))mate=true;
                        b.unmakeMove(m);
                    }
                    if(checks && !mate){
                        for(int depth=2;depth<=4;depth++){
                            int budget=80;
                            if(forcing(b,depth,budget)){
                                out<<ply<<"|"<<b.getFen()<<"|"<<uci::moveToUci(played)<<"||"<<legal.size()<<"|"<<checks<<";";
                                break;
                            }
                        }
                    }
                }
                b.makeMove(played);
                ++ply;
            }
            std::cout<<out.str()<<"\n";
        }catch(const std::exception&){std::cout<<"error\n";}
    }
}
