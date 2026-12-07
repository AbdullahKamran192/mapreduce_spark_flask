#!/usr/bin/env python3

import sys
import csv

from datetime import datetime
from datetime import date
from collections import OrderedDict
from dateutil.parser import parse


dates_sold_revenue = {}
dates_sold_quantity = {}

for fields in csv.reader(sys.stdin):
    id = fields[0]
    house_value = int(fields[1])
    date_sold = fields[2]
    postcode = fields[3]
    house_type = fields[4]
    old_new = fields[5]
    tenure_duration = fields[6]
    building_number = fields[7]
    unit_number = fields[8]
    street = fields[9]
    locality = fields[10]
    town = fields[11]
    district = fields[12]
    county = fields[13]
    category = fields[14]
    record_changes = fields[15]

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

    #print( "DAY MONTH IS ",day_month)

    # print(type(date_only))
    # print(f"Date is {date_only.date()}")

print("==================================")

# Ordered by date
dates_sold_revenue_ordered = OrderedDict(sorted(dates_sold_revenue.items(), key=lambda x: parse(x[0])))

for x in dates_sold_revenue_ordered:
    value = '{:,}'.format(dates_sold_revenue_ordered[x])
    print(x, value)


print("------------------------------------")

dates_sold_quantity_ordered = OrderedDict(sorted(dates_sold_quantity.items(), key=lambda x: parse(x[0])))

for x in dates_sold_quantity_ordered:
    value = '{:,}'.format(dates_sold_quantity_ordered[x])
    print(x, value)
