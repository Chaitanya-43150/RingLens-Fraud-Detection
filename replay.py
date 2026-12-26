from run import replay, read
import csv

if __name__=='__main__':
    import sys
    with open(sys.argv[2],'w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['application_id','arrival_risk','group_size','elapsed_ms'])
        w.writerows(replay(read(sys.argv[1])))
