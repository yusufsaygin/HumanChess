// Build with Disservin/chess-library (see README). Input: sample index and SAN mainline.
#include "chess.hpp"
#include <iostream>
#include <sstream>
using namespace chess;
int main(){
    std::string line;
    while(std::getline(std::cin,line)){
        std::istringstream in(line);
        std::ostringstream mates;
        unsigned sample;
        in >> sample;
        Board b;
        std::string san, task="-";
        int ply=0;
        try {
            while(in >> san){
                auto played=uci::parseSan(b,san);
                Movelist legal;
                movegen::legalmoves(legal,b);
                if(legal.size()>1){
                    bool opportunity=false, hit=false;
                    for(auto m:legal){
                        b.makeMove(m);
                        if(b.inCheck() && !movegen::anylegalmoves(b)){
                            opportunity=true;
                            hit |= m==played;
                        }
                        b.unmakeMove(m);
                    }
                    if(opportunity) mates<<" "<<ply<<":"<<hit;
                    else if(ply==sample) task=b.getFen()+" "+uci::moveToUci(played);
                }
                b.makeMove(played);
                ++ply;
            }
            std::cout<<task<<"|"<<mates.str()<<"\n";
        } catch(const std::exception&){std::cout<<"error\n";}
    }
}
