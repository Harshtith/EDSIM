# EDSIM
## Emergency Department Simulation
### Technical Documentation

**Project:** EDSIM – Emergency Department Simulation  
**Author:** Harshith  
**Implementation language:** Python  
**Interactive demonstration:** HTML  
**Repository:** https://github.com/Harshtith/EDSIM  
**Live demonstration:** https://harshtith.github.io/EDSIM/Demo/ed_simulator.html

---

# 1. Project Overview

EDSIM is a stochastic simulation project designed to investigate patient waiting times in an emergency department (ED).

The project explores how patient arrival patterns and available medical staff influence waiting times, service capacity and the accumulation of queues.

Rather than relying on a fixed set of patient arrivals, EDSIM uses probability distributions and Monte Carlo simulation to model the uncertainty inherent in emergency department operations.

The project was developed from first principles, beginning with a basic single-doctor queueing model and progressively introducing more complex features.

The central objective is to investigate how changes in staffing levels and patient arrival patterns affect the performance of an emergency department.

EDSIM is an experimental modelling tool, not a clinical decision-support system. Its results should be interpreted as outputs from a simplified mathematical model rather than predictions of actual hospital performance.

# 2. Project Objectives

The main objectives are:

1. Develop a working queueing simulation from scratch using Python.
2. Model random patient arrivals and treatment durations.
3. Validate the simulation against established theoretical queueing results.
4. Investigate the effects of increasing the number of available doctors.
5. Model variations in patient arrival rates throughout the day.
6. Introduce randomness between different days to represent unpredictable fluctuations in demand.
7. Use statistical analysis to evaluate the results, including means, standard errors and percentiles.
8. Provide an accessible demonstration through which users can explore the simulation.

# 3. Mathematical Foundations

## 3.1 Exponential Distribution

Patient arrivals are initially modelled using a Poisson process.

In a Poisson process, the time between consecutive arrivals follows an exponential distribution.

If the average arrival rate is λ patients per hour, the time between arrivals, X, follows:

X ~ Exponential(λ)

The probability density function is:

f(x) = λe^(-λx), for x ≥ 0.

The expected inter-arrival time is:

E(X) = 1/λ

The same distribution is used to generate treatment durations. If the average service rate is μ patients per hour, treatment duration follows an exponential distribution with mean:

E(S) = 1/μ

Random values are generated in Python using the inverse transform method:

X = -ln(1-U)/λ

where U is a uniformly distributed random number between zero and one.

This allows the simulation to generate random arrival gaps and treatment durations without relying on an external queueing simulation framework.

## 3.2 Queueing Theory

The initial prototype uses an M/M/1 queueing model.

This represents a system with:

- Markovian (Poisson) arrivals.
- Exponentially distributed service times.
- One server.
- A first-come, first-served queue.

For a stable M/M/1 system, the utilisation factor is:

ρ = λ/μ

The theoretical expected waiting time in the queue is:

Wq = λ / [μ(μ - λ)]

This relationship is valid when λ is less than μ.

The theoretical result provides a benchmark against which the simulation can be tested.

As the arrival rate approaches the service rate, utilisation increases and expected waiting times rise sharply.

This illustrates why relatively small increases in patient demand can create disproportionately large increases in waiting times.

## 3.3 Monte Carlo Simulation

A single simulation run is subject to randomness. Its results may differ significantly from the theoretical expectation.

To reduce the influence of individual random outcomes, EDSIM uses Monte Carlo simulation.

The process involves:

1. Running the queue simulation repeatedly.
2. Recording the resulting waiting times.
3. Calculating the mean across simulation runs.
4. Calculating the standard deviation and standard error.
5. Comparing the results with theoretical expectations.

The standard error is calculated as:

SE = s / √n

where:

- s is the sample standard deviation.
- n is the number of independent simulation runs.

Increasing the number of repetitions generally reduces the standard error, producing a more stable estimate of the expected result.

Random seeds are also used to make individual experiments reproducible.

# 4. System Architecture and Development Layers

EDSIM was developed incrementally, with each stage introducing additional complexity.

## 4.1 Initial Prototype: Single-Doctor Queue

The first implementation established the fundamental mechanics of the simulation.

A single doctor provides treatment to arriving patients.

For every patient, the simulation:

1. Generates a random inter-arrival time.
2. Calculates the patient's arrival time.
3. Generates a random treatment duration.
4. Determines when the doctor becomes available.
5. Calculates the patient's treatment start time.
6. Calculates the waiting time.
7. Updates the doctor's next available time.

The key timing relationship is:

Start time = max(Arrival time, Doctor free time)

Waiting time = Start time - Arrival time

Finish time = Start time + Treatment duration

This ensures that patients cannot begin treatment before arriving or before the doctor becomes available.

The initial prototype was tested against theoretical M/M/1 queueing results to establish that its core mechanics were functioning correctly.

## 4.2 Layer 1: Multiple Doctors

The first major extension introduced multiple doctors.

A traditional emergency department does not generally operate with only one doctor, so the original model was too restrictive.

Instead of maintaining one doctor availability variable, the simulation uses a list:

`doctor_free_at = [0] * number_of_doctors`

Each element represents the next available time of an individual doctor.

For every arriving patient, the simulation identifies the earliest available doctor.

The treatment start time becomes:

Start time = max(Arrival time, minimum doctor availability)

The corresponding doctor's availability is then updated after treatment.

This approach allows patients to be distributed across multiple doctors without requiring a separate queue for every doctor.

### Validation

The model was initially tested with one doctor to check that it reproduced the behaviour of the original prototype.

It was then tested with additional doctors.

The results showed a substantial reduction in waiting times when a second doctor was introduced.

Further experiments demonstrated diminishing returns: adding a third doctor still reduced waiting times, but the improvement was smaller than the improvement achieved by adding the second doctor.

### Measuring the 95th Percentile

An important limitation of using only the mean waiting time is that it can conceal patients who experience exceptionally long waits.

To address this, the simulation was extended to calculate the 95th percentile.

The 95th percentile represents the waiting time below which approximately 95% of observations fall.

Comparing the mean and 95th percentile provides a more informative assessment of queue performance.

This is particularly important when investigating whether staffing improvements benefit patients experiencing the longest delays.

## 4.3 Layer 2: Time-Varying Patient Arrivals

The second major extension introduces changing patient arrival rates.

A constant arrival rate is an oversimplification of emergency department demand.

In reality, patient arrivals fluctuate throughout the day.

To represent this, EDSIM uses a sinusoidal function to vary the arrival rate.

The rate at a given hour is defined as:

λ(t) = λ̄[1 + A sin(2π(t - 12)/24)]

where:

- λ̄ is the average arrival rate.
- A is the swing magnitude.
- t is the hour of the day.

The function produces a peak at 18:00 and a trough at 06:00.

The swing magnitude controls the extent of the fluctuation.

When A = 0, the arrival rate remains constant.

When A increases, the difference between busy and quiet periods becomes greater.

This makes it possible to investigate how uneven demand affects waiting times, even when the overall average arrival rate remains unchanged.

### Non-Homogeneous Poisson Process

To generate arrivals under a changing rate, EDSIM implements the Lewis–Shedler thinning algorithm.

The method works by:

1. Identifying the maximum arrival rate across the simulated period.
2. Generating candidate arrivals using an exponential distribution based on that maximum rate.
3. Calculating the actual arrival rate at each candidate's time.
4. Accepting or rejecting the candidate according to the ratio of the actual rate to the maximum rate.

The acceptance probability is:

P(accept) = λ(t) / λmax

This produces a non-homogeneous Poisson process, allowing the rate of patient arrivals to change over time.

### Results and Interpretation

Experiments showed that increasing the swing magnitude increased average waiting times.

An example experiment produced the following results:

| Swing magnitude | Average waiting time (hours) |
|---|---:|
| 0.0 | 0.869 |
| 0.3 | 1.222 |
| 0.6 | 2.041 |
| 0.9 | 3.088 |

These results demonstrate that uneven arrival patterns can substantially increase waiting times.

The underlying explanation is queue accumulation.

During periods of unusually high demand, patients can arrive faster than doctors can treat them. The resulting backlog can persist even after the arrival rate decreases.

Consequently, two systems with similar average arrival rates can experience very different waiting times depending on how demand is distributed throughout the day.

## 4.4 Layer 2B: Random Daily Demand Multipliers

A further limitation of the sinusoidal arrival model is that every simulated day follows the same arrival pattern.

Real emergency departments experience day-to-day variation.

To represent this, EDSIM introduces random daily multipliers.

A multiplier greater than one represents a busier-than-average day, while a multiplier below one represents a quieter day.

The multipliers are generated using a Gamma distribution:

M ~ Gamma(k, 1/k)

Using the shape-scale parameterisation:

E(M) = k × (1/k) = 1

Var(M) = k × (1/k)² = 1/k

This ensures that the expected daily multiplier is one, while the variance is controlled by k.

A smaller k produces greater variation between days. A larger k produces more consistent daily demand.

The multiplier is applied to the underlying arrival rate, allowing different days to have different levels of demand while preserving the intended average rate.

### Validation

The multiplier generator was tested using 10,000 generated values with k = 2.

The observed mean was approximately 1.013, compared with the theoretical mean of 1.

The observed variance was approximately 0.527, compared with the theoretical variance of 0.5.

These results were sufficiently close to the expected values to support the implementation.

### Experimental Results

With the average arrival rate set to 9 patients per hour, a swing magnitude of 0.6 and two doctors, the following example results were recorded:

| k | Average waiting time |
|---|---:|
| 1 | 73 hours |
| 2 | 40 hours |
| 5 | 16 hours |
| 50 | 3.2 hours |

A further experiment using 10,000 repetitions for k = 50 produced an average waiting time of approximately 2.08 hours.

The results suggest that day-to-day fluctuations can have a significant effect on waiting times.

Busy periods create backlogs that may take considerable time to clear, meaning that demand variability can be more damaging than a constant arrival rate with the same average.

# 5. Statistical Analysis and Validation

Validation was an important part of the development process.

Rather than assuming the simulation was correct because it produced plausible results, the underlying mechanics were tested against mathematical expectations.

The main validation methods included:

**Distribution validation**

The manually implemented exponential random-variable generator was compared against Python's built-in exponential distribution functionality and theoretical values.

**Queueing theory validation**

The initial single-doctor simulation was compared against the theoretical M/M/1 waiting-time equation.

**Monte Carlo validation**

Repeated simulation runs were used to distinguish genuine trends from random variation.

**Seed testing**

Different random seeds were used to determine whether observed results were consistent across independent experiments.

**Daily multiplier validation**

The Gamma multiplier generator was tested against its theoretical mean and variance.

**Sensitivity analysis**

Simulation parameters such as doctor count, arrival rate and swing magnitude were varied to investigate their influence on waiting times.

## 5.1 Initialisation Bias

One limitation identified during development was initialisation bias.

Every simulation run begins with an empty queue and available doctors.

This gives the first patients an artificial advantage because they do not experience the waiting times that would arise in an already operational department.

Short simulations are affected more strongly because the initial period represents a larger proportion of the total simulation.

Longer simulations reduce the relative influence of this initial period.

This explains why shorter simulation runs can underestimate the theoretical steady-state waiting time.

A more advanced implementation could introduce a warm-up period and exclude observations collected during that period.

## 5.2 Standard Error and Repetitions

The project also investigated the effect of increasing the number of Monte Carlo repetitions.

Comparisons between 20 and 100 runs showed that the standard error generally decreased as the number of repetitions increased.

This reinforces the importance of using sufficient repetitions when estimating expected waiting times.

A small number of runs may produce misleading conclusions because a few unusually busy simulations can disproportionately affect the mean.

# 6. Software Structure

The project is separated into Python files representing different stages of development.

| File | Purpose |
|---|---|
| `prototype.py` | Original single-doctor simulation prototype. |
| `layer1_multiple_doctors.py` | Multiple-doctor queueing implementation. |
| `layer2_time_varying.py` | Time-varying patient arrival model and further demand variation. |
| `Demo/ed_simulator.html` | Interactive HTML demonstration. |

The Python implementations use standard libraries including:

- `random` for stochastic number generation.
- `math` for mathematical calculations.
- `statistics` for statistical analysis.
- `matplotlib` for plotting and visualising simulation results.

The separation of development stages makes it easier to understand how the simulation evolved and to compare the behaviour of different models.

# 7. Interactive Demonstration

An HTML demonstration is provided to make the project more accessible.

Rather than requiring visitors to modify Python variables or understand the underlying source code, the demonstration provides an interface through which users can interact with the simulation.

The purpose of the demonstration is to communicate the model's functionality and make its outputs easier to explore.

The HTML demonstration was generated using AI assistance.

The underlying project concept, mathematical modelling, Python simulation development, experimentation, analysis and technical research were independently undertaken by the author.

The demonstration should therefore be understood as an AI-assisted visual interface to the project, rather than the original implementation of the simulation.

**Live demonstration:**

https://harshtith.github.io/EDSIM/Demo/ed_simulator.html

# 8. Limitations

Although EDSIM provides a useful experimental model, several limitations must be acknowledged.

## 8.1 Simplified Patient Behaviour

The simulation assumes that patients follow the specified arrival process and enter the queue.

It does not fully represent patients leaving without treatment, being redirected or arriving through different routes.

## 8.2 Simplified Treatment Times

Treatment durations follow an exponential distribution.

Actual treatment times depend on patient condition, complexity, investigations and clinical decisions.

A single service-rate parameter cannot capture all these differences.

## 8.3 Artificial Arrival Patterns

The sinusoidal arrival curve is a mathematical approximation rather than a curve fitted to actual NHS emergency department data.

The Gamma-distributed daily multipliers are also modelling assumptions.

Consequently, the results should not be interpreted as empirical predictions of a particular hospital.

## 8.4 Fixed Staffing

The model does not dynamically increase or decrease staffing in response to demand.

Real emergency departments may change staffing arrangements, redirect patients or introduce other operational responses.

Without these mechanisms, exceptionally busy simulated periods can produce unrealistic waiting times.

## 8.5 Initialisation Bias

Each simulation begins with an empty queue.

This creates an optimistic initial condition and can underestimate waiting times, particularly in shorter simulations.

## 8.6 Monte Carlo Uncertainty

A limited number of simulation runs can produce unstable estimates.

The results for highly variable daily demand are particularly sensitive to extreme observations.

Increasing the number of repetitions improves the reliability of the estimates but does not remove structural limitations in the underlying model.

# 9. Future Development

Potential extensions include:

- Implementing patient triage priorities so that urgent cases receive different queueing treatment.
- Introducing different categories of patients with different treatment durations.
- Incorporating more realistic hospital arrival data.
- Modelling dynamic staffing levels.
- Introducing more sophisticated patient routing and resource allocation.
- Improving the statistical analysis of extreme waiting times.
- Introducing warm-up periods to reduce initialisation bias.

A triage system is a particularly relevant future extension because emergency departments do not always operate on a simple first-come, first-served basis.

# 10. Conclusion

EDSIM demonstrates how stochastic modelling and simulation can be used to investigate the operational behaviour of an emergency department.

The project began with a basic single-server queue and developed into a more complex simulation incorporating multiple doctors, time-varying patient arrivals and random variation between days.

A significant part of the development process involved validating the mathematical implementation, investigating limitations and using repeated experiments to distinguish meaningful results from random variation.

One of the main findings is that average demand alone does not fully determine waiting times.

The distribution of patient arrivals is also important. Periods of unusually high demand can create backlogs that persist long after demand has returned to normal.

The project illustrates the value of combining probability theory, queueing theory, programming and statistical analysis to investigate complex real-world systems.

EDSIM remains a simplified experimental model, but it provides a foundation for further investigation into emergency department capacity and patient waiting times.

# 11. Authorship and AI Transparency

Transparency regarding authorship and the use of artificial intelligence is an important part of this project.

The following distinction applies:

**Independently developed by the author:**

- Project concept and objectives.
- Mathematical modelling and research.
- Python simulation implementations.
- Queueing logic and stochastic processes.
- Monte Carlo experiments.
- Statistical analysis and validation.
- Interpretation of results.
- Identification of model limitations.
- Development and organisation of the project.

**AI-assisted component:**

- The HTML demonstration interface in `Demo/ed_simulator.html` was generated with AI assistance to provide an accessible visual demonstration of the project.
- Assistance with research on complex mathematical techniques and distributions

The HTML demonstration is separate from the independently developed mathematical and Python modelling work.

The use of AI for the demonstration does not change the authorship of the underlying simulation research and implementation.
