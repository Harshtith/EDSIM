import random
import math
import statistics

average_arrival_rate = 9
service_rate = 5
number_of_doctors = 2
swing_magnitude = 0.6
simulation_hours = 2400
number_of_days = simulation_hours // 24


def Rate_At_Hour(hour, average_arrival_rate, swing_magnitude):
    return average_arrival_rate * (1 + swing_magnitude * math.sin(2 * math.pi * (hour - 12) / 24))


def Multiplier_Generator(k, days):
    list_of_multipliers = []
    for day in range(days):
        multiplier = random.gammavariate(k, 1 / k)
        list_of_multipliers.append(multiplier)
    return list_of_multipliers


def Arrival_Generator(average_arrival_rate, simulation_hours, swing_magnitude, daily_multipliers):
    # one ceiling for the whole run, high enough for the busiest day
    ceiling = average_arrival_rate * (1 + swing_magnitude) * max(daily_multipliers)
    clock = 0
    arrival_times = []

    while True:
        u = random.random()
        gap = -(math.log(1 - u)) / ceiling  # exponential gap at the ceiling rate
        clock += gap

        if clock >= simulation_hours:  # stop before the day lookup runs off the list
            break

        day = int(clock // 24)
        hour = clock % 24
        hour_rate = Rate_At_Hour(hour, average_arrival_rate, swing_magnitude) * daily_multipliers[day]

        y = random.random()
        if y < (hour_rate / ceiling):  # thinning: keep with probability rate / ceiling
            arrival_times.append(clock)

    return arrival_times


def Wait_Generator(arrival_times, service_rate, number_of_doctors):
    doctor_free_at = [0] * number_of_doctors
    wait_times = []
    for arrival in arrival_times:
        v = random.random()
        treatment = -(math.log(1 - v)) / service_rate
        start = max(arrival, min(doctor_free_at))
        wait = start - arrival

        wait_times.append(wait)

        finish = start + treatment
        index = doctor_free_at.index(min(doctor_free_at))
        doctor_free_at[index] = finish

    return wait_times


# ---- quick checks ----
random.seed(1)

# check 1: all multipliers = 1 should give Part A (about 9 per hour)
flat_days = [1.0] * number_of_days
arrivals = Arrival_Generator(average_arrival_rate, simulation_hours, swing_magnitude, flat_days)
print("flat multipliers:", len(arrivals) / simulation_hours)

# check 2: random multipliers (k = 2), average should still be about 9
daily_multipliers = Multiplier_Generator(2, number_of_days)
arrivals = Arrival_Generator(average_arrival_rate, simulation_hours, swing_magnitude, daily_multipliers)
print("random multipliers:", len(arrivals) / simulation_hours)

import matplotlib.pyplot as plt

# check: flat multipliers over 10 seeds (mean rate should be near 9)
rates = []
for seed in range(1, 11):
    random.seed(seed)
    flat_days = [1.0] * number_of_days
    arrivals = Arrival_Generator(average_arrival_rate, simulation_hours, swing_magnitude, flat_days)
    rates.append(len(arrivals) / simulation_hours)
print("flat check:", statistics.mean(rates))

# experiment: wait vs day-to-day variability (small k = more variable days)
k_list = [1, 2, 5, 50, 10000]
average_waits = []

for k in k_list:
    means = []
    for seed in range(1, 21):
        random.seed(seed)
        multipliers = Multiplier_Generator(k, number_of_days)
        arrivals = Arrival_Generator(average_arrival_rate, simulation_hours, swing_magnitude, multipliers)
        waits = Wait_Generator(arrivals, service_rate, number_of_doctors)
        means.append(statistics.mean(waits))
    average_waits.append(statistics.mean(means))
    print(k, average_waits[-1])

plt.plot(k_list, average_waits, marker="o")
plt.xscale("log")
plt.xlabel("k (bigger k = more predictable days)")
plt.ylabel("Average wait (hours)")
plt.title("Cost of unpredictable days")
plt.show()