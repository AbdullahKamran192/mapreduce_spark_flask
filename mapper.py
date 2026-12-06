#!/usr/bin/env python3

import sys
import csv

from datetime import datetime
from datetime import date

dates_sold_revenue = {}
dates_sold_quantity = {}

for fields in csv.reader(sys.stdin):
    id = fields[0]
    house_value = int(fields[1])
    date_time = fields[2]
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

    print(f"id: {id}, house value: {house_value}, date: {date_time}, postcode: {postcode}, house type: {house_type}, old_new: {old_new}, town: {town}, county: {county}")

    #dt_oject = datetime.strptime(date, "%Y-%m-%d %H:%M")

    date_only = datetime.strptime(date_time, "%Y-%m-%d %H:%M")

    day_month = f"{str(date_only.day).rjust(2, '0')}-{str(date_only.month).rjust(2, '0')}"

    if day_month in dates_sold_quantity:
        dates_sold_quantity[day_month] += 1
    else:
        dates_sold_quantity[day_month] = 1


    if day_month in dates_sold_revenue:
        dates_sold_revenue[day_month] += house_value
    else:
        dates_sold_revenue[day_month] = house_value

    print( "DAY MONTH IS ",day_month)

    # print(type(date_only))
    # print(f"Date is {date_only.date()}")

print("==================================")
for x in dates_sold_revenue:
    print(x, dates_sold_revenue[x])

print("------------------------------------")

for x in dates_sold_quantity:
    print(x, dates_sold_quantity[x])