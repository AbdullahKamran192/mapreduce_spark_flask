#!/usr/bin/env python3

import sys
import csv
import json

from datetime import datetime
from datetime import date
from collections import OrderedDict
from dateutil.parser import parse


county_statistics = {}
total_sold_quantity = 0
total_sold_revenue = 0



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

    if county not in county_statistics:
        county_statistics[county] = {
            "total_revenue": 0,
            "total_quantity": 0,
            "house_types": {
                "D": 0,
                "S": 0,
                "T": 0,
                "F": 0,
                "0": 0
            }
        }

    county_statistics[county]["total_revenue"] += house_value
    county_statistics[county]["total_quantity"] += 1
    county_statistics[county]["house_types"][house_type] += 1


# print(json.dumps(county_statistics, indent=4, sort_keys=True))

# print(total_sold_quantity)

# print(total_sold_revenue)


output = {
    "county_statistics": county_statistics,
    "total_sold_quantity": total_sold_quantity,
    "total_sold_revenue": total_sold_revenue
}

print(f"statistics\t{json.dumps(output)}")


"""
county_statistics = {
    "Surrey": {
        "total_revenue": ...,
        "total_quantity": ...,
        ...
    }
    "Kent": {
        "total_revenue": ...,
        "total_quantity": ...,
        ...
    }
}
total_sold_quantity = 0
total_sold_revenue = 0
...
"""