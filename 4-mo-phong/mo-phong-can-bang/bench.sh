cd "$(dirname "$0")"; until grep -q done simx.log; do sleep 3; done
xargs -P4 -L1 sh -c './sim3 $0 $1 $2 $3 $4 $5 outb/$0_$1_$2_$3_$4.json base' < jobsb > simb.log 2>&1; echo done >> simb.log
xargs -P4 -L1 sh -c './sim $0 $1 $2 $3 $4 $5 outw/$0_$1_$2_$3_$4.json' < jobsw > simw.log 2>&1
# đo thời gian: một tiến trình, không chạy gì khác song song
./sim3 null 40 0.3 0.12 0 50 bench/40.json all 60
./sim3 null 400 0.3 0.12 0 5 bench/400.json all 10
./sim3 null 4000 0.3 0.12 0 2 bench/4000.json all 2
echo done >> simw.log
