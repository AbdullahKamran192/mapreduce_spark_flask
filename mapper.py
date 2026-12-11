#!/usr/bin/env python3

import sys
import csv

from datetime import datetime
from datetime import date
from collections import OrderedDict
from dateutil.parser import parse


def calculate_weight(avg_value, min_avg_value, max_avg_value):
    if max_avg_value == min_avg_value:
        return 3.0

    weight = 1 + 4 * ((avg_value - min_avg_value) / (max_avg_value - min_avg_value))

    return weight





example_test_user_inputs = {
    "value": 500000,
    "house_type": 'D',
    "postcode": "GU1 5RF"
}


dates_sold_revenue = {}
dates_sold_quantity = {}
house_type_sold = {}

total_sold_quantity = 0
total_sold_revenue = 0

weights = {
    "national_sales_value": 1,
    "national_quantity_houses_sold": 2,
    "local_sales_value": 3,
    "local_quantity_sold": 3,
    "house_type_sold": 4,
    "similar_priced_houses_sold": 2,
}

for fields in csv.reader(sys.stdin):
    id = fields[0]
    house_value = int(fields[1])
    date_sold = fields[2]
    postcode = fields[3]
    house_type = fields[4]
    old_new = fields[5]
    tenure_duration = fields[6]
    building_number = fields[7]   # not required
    unit_number = fields[8] # not required
    street = fields[9] # not required
    locality = fields[10]
    town = fields[11]
    district = fields[12]
    county = fields[13]
    category = fields[14]
    record_changes = fields[15] # not required



    total_sold_quantity += 1
    total_sold_revenue += house_value

    #print(f"id: {id}, house value: {house_value}, date: {date_time}, postcode: {postcode}, house type: {house_type}, old_new: {old_new}, town: {town}, county: {county}")

    #dt_oject = datetime.strptime(date, "%Y-%m-%d %H:%M")

    #date_only = datetime.strptime(date_time, "%Y-%m-%d %H:%M")
    date_only = date_sold

    # day_month = f"{str(date_only.day).rjust(2, '0')}-{str(date_only.month).rjust(2, '0')}"

    if date_only in dates_sold_quantity:
        dates_sold_quantity[date_only] += 1
    else:
        dates_sold_quantity[date_only] = 1


    if date_only in dates_sold_revenue:
        dates_sold_revenue[date_only] += house_value
    else:
        dates_sold_revenue[date_only] = house_value


    #detached_house = 1 if house_type == 'D' else 0 

    if (date_only, house_type) in house_type_sold:
        house_type_sold[(date_only, house_type)] += 1
    else:
        house_type_sold[(date_only, house_type)] = 1

    

    #print( "DAY MONTH IS ",day_month)

    # print(type(date_only))
    # print(f"Date is {date_only.date()}")

print("==================================")

print("Revenue per date: \n")

# Ordered by date
dates_sold_revenue_ordered = OrderedDict(sorted(dates_sold_revenue.items(), key=lambda x: parse(x[0])))

normalised_dates_sold_revenue = {}

for x in dates_sold_revenue_ordered:
    normalised_value = dates_sold_revenue_ordered[x] / total_sold_revenue
    normalised_dates_sold_revenue[x] = normalised_value

# print each date normalised value
for x in normalised_dates_sold_revenue:
    value = '{:,.2f}'.format(normalised_dates_sold_revenue[x])
    print(x, value)


# # print each date and revenue sold
# for x in dates_sold_revenue_ordered:
#     value = '{:,}'.format(dates_sold_revenue_ordered[x])
#     print(x, value)


print("------------------------------------")

revenue_per_month={}

print("Reveunue per month")

#combine revenue sold per date into months (1 to 12)
for k,v in dates_sold_revenue_ordered.items():
    k_to_date = datetime.strptime(k, "%Y-%m-%d %H:%M")
    month = k_to_date.month

    if month in revenue_per_month:
        revenue_per_month[month] += v
    else:
        revenue_per_month[month] = v


# print revenue per month
for month in revenue_per_month:
    value = '{:,}'.format(revenue_per_month[month])
    print("month: ", month, "revenue: ", value)


print("------------------------------------")

print("House type sold per date")


# for x in house_type_sold:
#     print(x, house_type_sold[x])

#print property quantity sold for this user's property type.

user_property_type_sold_per_date = {}
total_user_property_type_sold = 0
normalised_user_property_type_sold = {}

for k, value in house_type_sold.items():
    if k[1] == example_test_user_inputs["house_type"]:
        #print(k, value)
        user_property_type_sold_per_date[k] = value
        total_user_property_type_sold += value

for k, value in user_property_type_sold_per_date.items():
    normalised_user_property_type_sold[k] = value / total_user_property_type_sold

for x in normalised_user_property_type_sold:
    print(x, normalised_user_property_type_sold[x])




print("------------------------------------")


print("Quantity per date: \n")


dates_sold_quantity_ordered = OrderedDict(sorted(dates_sold_quantity.items(), key=lambda x: parse(x[0])))

normalised_date_sold_quantity = {}

for x in dates_sold_quantity_ordered:
    normalised_value = dates_sold_quantity_ordered[x] / total_sold_quantity
    normalised_date_sold_quantity[x] = normalised_value

for x in normalised_date_sold_quantity:
    value = '{:,.2f}'.format(normalised_date_sold_quantity[x])
    print(x, value)


# for x in dates_sold_quantity_ordered:
#     normalised_value = dates_sold_quantity_ordered[x] / total_sold_quantity
#     #value = '{:,}'.format(dates_sold_quantity_ordered[x])
#     value = '{:,.2f}'.format(normalised_value)
#     print(x, value)
