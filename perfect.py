import heapq
import pandas as pd
def simulation(MC, RTCL, nonRTCL, rt_arrival_time, nonrt_arrival_time, rt_service_time, nonrt_service_time, SCL, server_state, nRT, nnonRT, remaining_nonRT_service, MC_threshold):
    # Priority Queue for event management
    min_time_deciding_queue = []  # Min-heap to store events (time, event_type)
    event_log = []  # List to store event history
    
    # Insert initial events into heapq (event time, event type)
    heapq.heappush(min_time_deciding_queue, (RTCL, 0))
    heapq.heappush(min_time_deciding_queue, (nonRTCL, 1))
    heapq.heappush(min_time_deciding_queue, (SCL, 2))
    
    # Log initial state
    event_log.append([MC, RTCL, nonRTCL, "Non RT", nRT, nnonRT, SCL, server_state, "No"])

    while MC < MC_threshold:
        
        MC, event_type = heapq.heappop(min_time_deciding_queue)
        preemption = "No"
        
        if event_type == 0:
            next_rt = MC + rt_arrival_time
            RTCL = next_rt  # Update RTCL
            heapq.heappush(min_time_deciding_queue, (next_rt, 0))
            
            if server_state == 1:
                nRT += 1  
            elif server_state == 0:
                server_state = 1
                SCL = MC + rt_service_time
                heapq.heappush(min_time_deciding_queue, (SCL, 2))
            elif server_state == 2:
                nnonRT+=1
                remaining_nonRT_service = SCL - MC
                preemption = "Yes"
                if remaining_nonRT_service == 0 :
                    preemption = "No"
                    nnonRT-=1
                server_state = 1
                SCL = MC + rt_service_time
                heapq.heappush(min_time_deciding_queue, (SCL, 2))
                _remove_old_completion(min_time_deciding_queue, MC)

        elif event_type == 1:
            next_nonrt = MC + nonrt_arrival_time
            nonRTCL = next_nonrt  # Update nonRTCL
            nnonRT += 1  # Increment nonRT queue count
            heapq.heappush(min_time_deciding_queue, (next_nonrt, 1))
            
            if server_state == 0:
                nnonRT -= 1
                server_state = 2
                SCL = MC + nonrt_service_time
                heapq.heappush(min_time_deciding_queue, (SCL, 2))

        elif event_type == 2:
            
            if server_state == 1:
                if nRT > 0:
                    nRT -= 1
                    SCL = MC + rt_service_time
                    heapq.heappush(min_time_deciding_queue, (SCL, 2))
                elif nnonRT > 0:
                    server_state = 2
                    nnonRT-=1
                    if remaining_nonRT_service > 0:
                         
                        SCL = MC + remaining_nonRT_service
                        remaining_nonRT_service = 0
                    else:
                        
                        SCL = MC + nonrt_service_time
                    heapq.heappush(min_time_deciding_queue, (SCL, 2))
                else:
                    server_state = 0
            elif server_state == 2:
                if nnonRT > 0:
                    
                    if remaining_nonRT_service > 0:
                        nnonRT -= 1
                        server_state = 2
                        SCL = MC + remaining_nonRT_service
                        remaining_nonRT_service = 0
                        heapq.heappush(min_time_deciding_queue, (SCL, 2))
                    elif nRT > 0:
                        nRT-=1
                        server_state = 1
                        SCL = MC + rt_service_time
                        heapq.heappush(min_time_deciding_queue, (SCL, 2))
                    elif nnonRT > 0:
                        nnonRT-=1
                        SCL = MC + nonrt_service_time
                         
                        heapq.heappush(min_time_deciding_queue, (SCL, 2))
                    else:
                        server_state = 0
        if(remaining_nonRT_service>0):
            preemption = "Yes"
        # Log event with updated values
        event_log.append([MC, RTCL, nonRTCL, event_type, nRT, nnonRT, SCL, server_state, preemption])
    
    # Convert event log to DataFrame and display
    df = pd.DataFrame(event_log, columns=['MC', 'RTCL', 'nonRTCL',"Event Type", 'N-RT', 'N-NonRt', 'SCL', 'Server Status', 'Pre-empted'])
    print(df)


def _remove_old_completion(min_time_deciding_queue, current_time):
    """
    Removes exactly ONE old 'SERVICE_COMPLETION' event from the queue
    if it is in the future (scheduled after the preemption time).
    This prevents the 'extra' completion that no longer applies.
    """
    for i, (et, etype) in enumerate(min_time_deciding_queue):
        # etype == 2 => SERVICE_COMPLETION, and et > current_time => scheduled after preemption
        if etype == 2 and et > current_time:
            min_time_deciding_queue.pop(i)
            heapq.heapify(min_time_deciding_queue)
            break

def main():
    rt_arrival_time = float(input("Enter mean inter-arrival time of RT messages: "))
    nonrt_arrival_time = float(input("Enter mean inter-arrival time of nonRT messages: "))
    rt_service_time = float(input("Enter mean service time of an RT message: "))
    nonrt_service_time = float(input("Enter mean service time of an nonRT message: "))
    MC = 0.0     
    SCL =  4
    server_state  = 2
    RTCL = 3
    nonRTCL = 5
    nRT = 0 
    nnonRT = 0  
    remaining_nonRT_service = 0.0
    MC_threshold = 50
    simulation(MC, RTCL,nonRTCL,rt_arrival_time,nonrt_arrival_time,rt_service_time,nonrt_service_time , SCL, server_state, nRT, nnonRT, remaining_nonRT_service, MC_threshold)


if __name__ == "__main__":
    main()