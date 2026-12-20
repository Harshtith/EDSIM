import random
import math
import statistics
import matplotlib.pyplot as plt
 
arrival_rate = 4.5
service_rate = 5




def Monte_Carlo(number_of_patients, seed, arrival_rate, service_rate):
    random.seed(seed)

    arrival_times = [0.0]

    doctor_free_at = 0
    wait_sum = 0 
    for i in range(number_of_patients):
        u = random.random()
        gap = -(math.log(1-u))/arrival_rate # Using Exponential Distribution to calculate random gaps
        v = random.random()

        
        

        arrival_time = arrival_times[-1]+gap
        treatment = -(math.log(1-v))/service_rate
        if arrival_time > doctor_free_at: #Chooses the later time to prevent the initial negative wait times
            start = arrival_time
        else:
            start = doctor_free_at
        wait = start - arrival_time

        wait_sum += wait

        finish = start + treatment
        doctor_free_at = finish
        arrival_times.append(arrival_time) #Using [-1] is better than [i] because it always retrieves last item.



    return wait_sum/(len(arrival_times) - 1)

wait_times = []
runs = 100
patients = 10000

patient_count_list = [50,100,500,1000,5000,10000]
mean_list = []
standard_errors_list = []


for patient_count in patient_count_list:
    wait_times = []
    for i in range(runs):
        wait_times.append(Monte_Carlo(patient_count,i+1,arrival_rate,service_rate))

    mean = statistics.mean(wait_times)
    standard_deviation = statistics.stdev(wait_times)
    standard_error = standard_deviation/math.sqrt(runs)
    #interval = f"{mean - 2*(standard_error)} upto {mean+2*(standard_error)}"

    mean_list.append(mean)
    standard_errors_list.append(standard_error)

#print(wait_times)



#Finding the mean and standard deviation


plt.errorbar(patient_count_list, mean_list, yerr=standard_errors_list)
plt.axhline(y=1.8, color="red", label="Theory Line")
plt.xscale("log")

plt.xlabel("Patients per run")
plt.ylabel("Average wait(hours)")
plt.title("Does a short run underestimate the wait?")
plt.legend()
plt.show()


