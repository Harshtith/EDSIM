import random
import math
import statistics
import matplotlib.pyplot as plt
 
arrival_rate = 4.5
service_rate = 5
number_of_doctors = 1




def Monte_Carlo(number_of_patients, seed, arrival_rate, service_rate, number_of_doctors):
    random.seed(seed)

    arrival_times = [0.0]

    doctor_free_at = [0]*number_of_doctors
    wait_times = []
    for i in range(number_of_patients):
        u = random.random()
        gap = -(math.log(1-u))/arrival_rate # Using Exponential Distribution to calculate random gaps
        v = random.random()

        
        

        arrival_time = arrival_times[-1]+gap
        treatment = -(math.log(1-v))/service_rate
        start = max(arrival_time, min(doctor_free_at))
        wait = start - arrival_time

        wait_times.append(wait)

        finish = start + treatment
        index = doctor_free_at.index(min(doctor_free_at))
        doctor_free_at[index] = finish
        arrival_times.append(arrival_time) #Using [-1] is better than [i] because it always retrieves last item.



    return wait_times


# runs = 20

# doctor_count_list = [1,2,3]
# mean_list = []
# standard_errors_list = []


# for doctor in doctor_count_list:
#     wait_times = []
#     for i in range(runs):
#         wait_times.append(Monte_Carlo(10000,i+1,arrival_rate,service_rate, doctor))

#     mean = statistics.mean(wait_times)
#     standard_deviation = statistics.stdev(wait_times)
#     standard_error = standard_deviation/math.sqrt(runs)
#     #interval = f"{mean - 2*(standard_error)} upto {mean+2*(standard_error)}"

#     mean_list.append(mean*60)
#     standard_errors_list.append(standard_error)

# for doctors, mean, se in zip(doctor_count_list, mean_list, standard_errors_list):
#     print(doctors, mean, se)

# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

# # left plot: bars
# bars = ax1.bar(doctor_count_list, mean_list)
# ax1.bar_label(bars, fmt="%.1f")
# ax1.set_xlabel("Number of doctors")
# ax1.set_ylabel("Average wait (minutes)")
# ax1.set_title("Bar chart")

# # right plot: line
# ax2.plot(doctor_count_list, mean_list, marker="o")
# ax2.set_xlabel("Number of doctors")
# ax2.set_ylabel("Average wait (minutes)")
# ax2.set_title("Line graph")

# plt.show()
doctor_count_list = [1, 2, 3]
mean_list = []
percentile_list = []

for doctor in doctor_count_list:
    means = []
    percentiles = []
    for seed in range(1, 21):
        waits = Monte_Carlo(10000, seed, 4.5, 5, doctor)
        means.append(statistics.mean(waits))
        percentiles.append(statistics.quantiles(waits, n=100)[94])
    mean_list.append(statistics.mean(means) * 60)
    percentile_list.append(statistics.mean(percentiles) * 60)

for d, avg, p95 in zip(doctor_count_list, mean_list, percentile_list):
    print(d, avg, p95)

x_left = [0.8, 1.8, 2.8]
x_right = [1.2, 2.2, 3.2]

plt.bar(x_left, mean_list, width=0.4, label="Average wait")
plt.bar(x_right, percentile_list, width=0.4, label="95th percentile")

plt.xticks([1, 2, 3])
plt.xlabel("Number of doctors")
plt.ylabel("Wait (minutes)")
plt.title("Average vs 95th percentile wait")
plt.legend()
plt.show()




