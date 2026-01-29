import heapq
import pandas as pd
import random
import math

def generate_exponential(mean):
    return -mean * math.log(random.random())

def simulation(MC, RTCL, nonRTCL, rt_arrival_time, nonrt_arrival_time, rt_service_time, nonrt_service_time, SCL, server_state, nRT, nnonRT, remaining_nonRT_service, MC_threshold):
    
    min_time_deciding_queue = []  
    iteration_data_log = []   
    
    heapq.heappush(min_time_deciding_queue, (RTCL, 0))
    heapq.heappush(min_time_deciding_queue, (nonRTCL, 1))
    heapq.heappush(min_time_deciding_queue, (SCL, 2))
    
    iteration_data_log.append([MC, RTCL, nonRTCL, nRT, nnonRT, SCL, server_state, "No"])

    while MC < MC_threshold:
        if min_time_deciding_queue[0][1] == 2 and min_time_deciding_queue[0][0] < SCL:
            heapq.heappop(min_time_deciding_queue)
            continue
        MC, event_type = heapq.heappop(min_time_deciding_queue)
        preemption = "No"
        
        match event_type:
            case 0:
                next_rt = MC + generate_exponential(rt_arrival_time)
                RTCL = next_rt  
                heapq.heappush(min_time_deciding_queue, (next_rt, 0))
                
                match server_state:
                    case 1:
                        nRT += 1  
                    case 0:
                        server_state = 1
                        SCL = MC + generate_exponential(rt_service_time)
                        heapq.heappush(min_time_deciding_queue, (SCL, 2))
                    case 2:
                        nnonRT += 1
                        remaining_nonRT_service = SCL - MC
                        preemption = "Yes"
                        if remaining_nonRT_service == 0:
                            preemption = "No"
                            nnonRT -= 1
                        server_state = 1
                        SCL = MC + generate_exponential(rt_service_time)
                        heapq.heappush(min_time_deciding_queue, (SCL, 2))
                     
            
            case 1:
                next_nonrt = MC + generate_exponential(nonrt_arrival_time)
                nonRTCL = next_nonrt   
                nnonRT += 1   
                heapq.heappush(min_time_deciding_queue, (next_nonrt, 1))
                
                if server_state == 0:
                    nnonRT -= 1
                    server_state = 2
                    SCL = MC + generate_exponential(nonrt_service_time)
                    heapq.heappush(min_time_deciding_queue, (SCL, 2))
            
            case 2:
                match server_state:
                    case 1:
                        if nRT > 0:
                            nRT -= 1
                            SCL = MC + generate_exponential(rt_service_time)
                            heapq.heappush(min_time_deciding_queue, (SCL, 2))
                        elif nnonRT > 0:
                            server_state = 2
                            nnonRT -= 1
                            if remaining_nonRT_service > 0:
                                SCL = MC + remaining_nonRT_service
                                remaining_nonRT_service = 0
                            else:
                                SCL = MC + generate_exponential(nonrt_service_time)
                            heapq.heappush(min_time_deciding_queue, (SCL, 2))
                        else:
                            server_state = 0
                    
                    case 2:
                        if nnonRT > 0:
                            if remaining_nonRT_service > 0:
                                nnonRT -= 1
                                server_state = 2
                                SCL = MC + remaining_nonRT_service
                                remaining_nonRT_service = 0
                                heapq.heappush(min_time_deciding_queue, (SCL, 2))
                            elif nRT > 0:
                                nRT -= 1
                                server_state = 1
                                SCL = MC + generate_exponential(rt_service_time)
                                heapq.heappush(min_time_deciding_queue, (SCL, 2))
                            elif nnonRT > 0:
                                nnonRT -= 1
                                SCL = MC + generate_exponential(nonrt_service_time)
                                heapq.heappush(min_time_deciding_queue, (SCL, 2))
                            else:
                                server_state = 0
        
        if remaining_nonRT_service > 0:
            preemption = "Yes"
        
        iteration_data_log.append([MC, RTCL, nonRTCL, nRT, nnonRT, SCL, server_state, preemption])
    
    df = pd.DataFrame(iteration_data_log, columns=['MC', 'RTCL', 'nonRTCL', 'N-RT', 'N-NonRt', 'SCL', 'Server Status', 'Pre-empted'])
    print(df)

def main():
    rt_arrival_time = float(input("Enter mean inter-arrival time of RT messages: "))
    nonrt_arrival_time = float(input("Enter mean inter-arrival time of nonRT messages: "))
    rt_service_time = float(input("Enter mean service time of an RT message: "))
    nonrt_service_time = float(input("Enter mean service time of a nonRT message: "))
    MC = 0.0     
    SCL =  4
    server_state  = 2
    RTCL = 3
    nonRTCL = 5
    nRT = 0 
    nnonRT = 0  
    remaining_nonRT_service = 0.0
    MC_threshold = 200
    simulation(MC, RTCL, nonRTCL, rt_arrival_time, nonrt_arrival_time, rt_service_time, nonrt_service_time , SCL, server_state, nRT, nnonRT, remaining_nonRT_service, MC_threshold)

if __name__ == "__main__":
    main()
