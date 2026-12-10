from math import sqrt

def average(list) :
    average = 0
    for i in list :
        average += i
    average /= len(list)
    return average

def median(list) :
    list = sorted(list)
    if len(list)%2==0:
        index = len(list)//2-1
        median = (list[index] + list[index+1])/2
    else :
        index = int((len(list)+1)/2 -1)
        median = list[index]
    return median

def quartiles(list):
    list = sorted(list)
    index = (len(list)+3)//4 -1
    quartile1 = list[index]
    index = (3*len(list)+3)//4 -1
    quartile3 = list[index]
    return quartile1, quartile3

def interquartile_range(list):
    quartile1, quartile3=quartiles(list)
    iqr = quartile3-quartile1
    return iqr

def variance(list):
    average_nb = average(list)
    variance = 0
    for i in range(len(list)):
        variance+=(list[i]-average_nb)**2
    variance/=len(list)
    return variance

def standard_deviation(list):
    std_dev = sqrt(variance(list))
    return std_dev
