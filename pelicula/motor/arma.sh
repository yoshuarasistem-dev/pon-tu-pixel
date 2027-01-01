#!/bin/bash
# mete los ratos corregidos en las partes B y C (se vuelve a guardar esa parte, calidad 13)
O=C:/PROYECTO/motor/partes/v10; Q=C:/PROYECTO/motor/parches10; N="-an -c:v h264_nvenc -preset p5 -tune hq -rc constqp -qp 13 -bf 0 -g 2000 -pix_fmt yuv420p -r 24"
t(){ echo "trim=start_frame=$1:end_frame=$2,setpts=PTS-STARTPTS"; }
ffmpeg -v error -y -i $O/b/parte.mp4 -i $Q/p1/parte.mp4 -i $Q/p2/parte.mp4 -filter_complex "[0]split=3[x][y][z];[x]$(t 0 384)[a];[1]$(t 0 576)[b];[y]$(t 960 1584)[c];[2]$(t 0 312)[d];[z]$(t 1896 6288)[e];[a][b][c][d][e]concat=n=5:v=1:a=0[v]" -map "[v]" $N $O/b_ok.mp4 &
ffmpeg -v error -y -i $O/c/parte.mp4 -i $Q/p3/parte.mp4 -i $Q/p4/parte.mp4 -filter_complex "[0]split=3[x][y][z];[x]$(t 0 2304)[a];[1]$(t 0 1008)[b];[y]$(t 3312 3384)[c];[2]$(t 0 240)[d];[z]$(t 3624 3696)[e];[a][b][c][d][e]concat=n=5:v=1:a=0[v]" -map "[v]" $N $O/c_ok.mp4 &
wait; for k in b c; do echo "$k $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $O/${k}_ok.mp4)"; done
