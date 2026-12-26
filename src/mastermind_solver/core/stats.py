from math import sqrt

def average(values) :
    average = 0
    for i in values :
        average += i
    average /= len(values)
    return average

def median(values) :
    values = sorted(values)
    if len(values)%2==0:
        index = len(values)//2-1
        median = (values[index] + values[index+1])/2
    else :
        index = int((len(values)+1)/2 -1)
        median = values[index]
    return median

def quartiles(values):
    values = sorted(values)
    index = (len(values)+3)//4 -1
    quartile1 = values[index]
    index = (3*len(values)+3)//4 -1
    quartile3 = values[index]
    return quartile1, quartile3

def interquartile_range(values):
    quartile1, quartile3=quartiles(values)
    iqr = quartile3-quartile1
    return iqr

def variance(values):
    average_nb = average(values)
    variance = 0
    for i in range(len(values)):
        variance+=(values[i]-average_nb)**2
    variance/=len(values)
    return variance

def standard_deviation(values):
    std_dev = sqrt(variance(values))
    return std_dev