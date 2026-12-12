import sys
import json

def calculate_weight(value, min_value, max_value):
    if max_value == min_value:
        return 3.0

    weight = round(1 + 4 * ((value - min_value) / (max_value - min_value)), 2)

    return weight

def find_min_max_factor(county_statistics, factor):
    highest_factor_county = None # County with highest revenue
    lowest_factor_county = None # County with lowest revenue

    for county, stats in county_statistics.items():
        if highest_factor_county is None or stats[factor] > county_statistics[highest_factor_county][factor]:
            highest_factor_county = county

        if lowest_factor_county is None or stats[factor] < county_statistics[lowest_factor_county][factor]:
            lowest_factor_county = county

    return (lowest_factor_county, highest_factor_county)


print("====================== REDUCE PHASE ======================")

total_sold_quantity = 0
total_sold_revenue = 0
county_statistics = {}

weights = {
    "national_weight": 1
}

for line in sys.stdin:
    key, value = line.strip().split("\t", 1)

    data = json.loads(value)

    total_sold_quantity += data["total_sold_quantity"]
    total_sold_revenue += data["total_sold_revenue"]

    for county, value in data["county_statistics"].items():
        if county not in county_statistics:
            county_statistics[county] = value

        else:
            county_statistics[county]["total_revenue"] += value["total_revenue"]
            county_statistics[county]["total_quantity"] += value["total_quantity"]

            for house_type, quantity in value["house_types"].items():
                county_statistics[county]["house_types"][house_type] += quantity


print(json.dumps(county_statistics,indent=4, sort_keys=True))
print(total_sold_quantity)
print(total_sold_revenue)


(lowest_revenue_county, highest_revenue_county) = find_min_max_factor(county_statistics, "total_revenue")
(lowest_quantity_county, highest_quantity_county) = find_min_max_factor(county_statistics, "total_quantity")
    

min_revenue = county_statistics[lowest_revenue_county]["total_revenue"]
max_revenue = county_statistics[highest_revenue_county]["total_revenue"]

min_quantity = county_statistics[lowest_quantity_county]["total_quantity"]
max_quantity = county_statistics[highest_quantity_county]["total_quantity"]


for county, stats in county_statistics.items():
    if county not in weights:
        weights[county] = {}

    weights[county]["local_revenue_weight"] = calculate_weight(stats["total_revenue"], min_revenue, max_revenue)
    weights[county]["local_quantity_weight"] = calculate_weight(stats["total_quantity"], min_quantity, max_quantity)



print(json.dumps(weights, indent=4, sort_keys=True))

"""
weights = {
    "national_weight": 1,
    "Surrey": {
        "local_revenue_weight": 3.4,
        "local_quantity_weight": 3.0,
        ....
    },
    "Kent": {
        "local_revenue_weight": 2.2,
        "local_quantity_weight": 2.4,
        ....
    }
}

"""