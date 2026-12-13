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

        match factor:
            case 'total_revenue' | 'total_quantity':
                value = stats[factor]
            case "D" | "S" | "T" | "F" | "O":
                value = stats["house_types"][factor]
            case _:
                return "unkown"


        if highest_factor_county is None or value > highest_value:
            highest_factor_county =  county
            highest_value = value

        if lowest_factor_county is None or value < lowest_value:
            lowest_factor_county = county
            lowest_value = value

    return(lowest_factor_county, highest_factor_county)


print("====================== REDUCE PHASE ======================")


total_sold_quantity = 0
total_sold_revenue = 0
county_statistics = {}
postcode_districts_statistics = {}

weights = {
    "national_weight": 1,
    "county_weights": {},
    "postcode_weights": {}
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

    for district, value in data["postcode_district_statistics"].items():
        if district not in postcode_districts_statistics:
            postcode_districts_statistics[district] = value

        else:
            postcode_districts_statistics[district]["total_revenue"] += value["total_revenue"]
            postcode_districts_statistics[district]["total_quantity"] += value["total_quantity"]

            for house_type, quantity in value["house_types"].items():
                postcode_districts_statistics[district]["house_types"][house_type] += quantity


# print(json.dumps(county_statistics,indent=4, sort_keys=True))
# print(total_sold_quantity)
# print(total_sold_revenue)

weights["total_sold_quantity"] = total_sold_quantity
weights["total_sold_revenue"] = total_sold_revenue


(lowest_revenue_county_name, highest_revenue_county_name) = find_min_max_factor(county_statistics, "total_revenue")
(lowest_quantity_county_name, highest_quantity_county_name) = find_min_max_factor(county_statistics, "total_quantity")
(lowest_revenue_postcode_district_name, highest_revenue_postcode_district_name) = find_min_max_factor(postcode_districts_statistics, "total_revenue")
(lowest_quantity_postcode_district_name, highest_quantity_postcode_district_name) = find_min_max_factor(postcode_districts_statistics, "total_quantity")

    

lowest_county_revenue = county_statistics[lowest_revenue_county_name]["total_revenue"]
highest_county_revenue = county_statistics[highest_revenue_county_name]["total_revenue"]
lowest_postcode_district_revenue = postcode_districts_statistics[lowest_revenue_postcode_district_name]["total_revenue"]
highest_postcode_district_revenue = postcode_districts_statistics[highest_revenue_postcode_district_name]["total_revenue"]


lowest_county_quantity = county_statistics[lowest_quantity_county_name]["total_quantity"]
highest_county_quantity = county_statistics[highest_quantity_county_name]["total_quantity"]
lowest_postcode_district_quantity = postcode_districts_statistics[lowest_quantity_postcode_district_name]["total_quantity"]
highest_postcode_district_quantity = postcode_districts_statistics[highest_quantity_postcode_district_name]["total_quantity"]


house_types = ["D", "S", "T", "F", "O"]

county_house_type_min_max = {}

for house_type in house_types:
    lowest_county, highest_county = find_min_max_factor(county_statistics, house_type)

    county_house_type_min_max[house_type] = {
        "min": county_statistics[lowest_county]["house_types"][house_type],
        "max": county_statistics[highest_county]["house_types"][house_type]
    }

postcode_district_house_type_min_max = {}

for house_type in house_types:
    lowest_postcode_district, highest_postcode_district = find_min_max_factor(postcode_districts_statistics, house_type)

    postcode_district_house_type_min_max[house_type] = {
        "min": postcode_districts_statistics[lowest_postcode_district]["house_types"][house_type],
        "max": postcode_districts_statistics[highest_postcode_district]["house_types"][house_type]
    }


for county, stats in county_statistics.items():
    if county not in weights:
        weights["county_weights"][county] = {}

    weights["county_weights"][county]["local_total_sold_revenue"] = stats["total_revenue"]
    weights["county_weights"][county]["local_total_sold_quantity"] = stats["total_quantity"]
    weights["county_weights"][county]["local_house_type_quantity"] = stats["house_types"]


    weights["county_weights"][county]["local_revenue_weight"] = calculate_weight(stats["total_revenue"], lowest_county_revenue, highest_county_revenue)
    weights["county_weights"][county]["local_quantity_weight"] = calculate_weight(stats["total_quantity"], lowest_county_quantity, highest_county_quantity)

    weights["county_weights"][county]["local_house_type_weight"] = {}

    for house_type in house_types:

        quantity = stats["house_types"][house_type]

        min_quantity_type = county_house_type_min_max[house_type]["min"]
        max_quantity_type = county_house_type_min_max[house_type]["max"]

        weights["county_weights"][county]["local_house_type_weight"][house_type] = calculate_weight(quantity, min_quantity_type, max_quantity_type)


for postcode_district, stats in postcode_districts_statistics.items():
    if postcode_district not in weights:
        weights["postcode_weights"][postcode_district] = {}

    weights["postcode_weights"][postcode_district]["local_total_sold_revenue"] = stats["total_revenue"]
    weights["postcode_weights"][postcode_district]["local_total_sold_quantity"] = stats["total_quantity"]
    weights["postcode_weights"][postcode_district]["local_house_type_quantity"] = stats["house_types"]



    weights["postcode_weights"][postcode_district]["local_revenue_weight"] = calculate_weight(stats["total_revenue"], lowest_postcode_district_revenue, highest_postcode_district_revenue)
    weights["postcode_weights"][postcode_district]["local_quantity_weight"] = calculate_weight(stats["total_quantity"], lowest_postcode_district_quantity, highest_postcode_district_quantity)

    weights["postcode_weights"][postcode_district]["local_house_type_weight"] = {}

    for house_type in house_types:

        quantity = stats["house_types"][house_type]

        min_quantity_type = postcode_district_house_type_min_max[house_type]["min"]
        max_quantity_type = postcode_district_house_type_min_max[house_type]["max"]

        weights["postcode_weights"][postcode_district]["local_house_type_weight"][house_type] = calculate_weight(quantity, min_quantity_type, max_quantity_type)



print(json.dumps(weights, indent=4, sort_keys=True))

"""
weights = {
    "national_weight": 1,
    "county_weights": {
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
        ...
    },
    
    "postcode_weights": {
        "GU1": {
            "local_quantity_weight": ...,
            "local_revenue_weight": ...
        }
        "GU11": {
            "local_quantity_weight": ...,
            "local_revenue_Weight": ...
        },
        "RG7": {
            "local_quantity_weight": ...,
            "local_revenue_Weight": ...
        }
        ...
    }
}

"""

"""
====================== REDUCE PHASE ======================
{
    "county_weights": {
        "ESSEX": {
            "local_house_type_weight": {
                "D": 3.0,
                "F": 3.0,
                "O": 3.0,
                "S": 3.0,
                "T": 3.0
            },
            "local_quantity_weight": 3.0,
            "local_revenue_weight": 3.0
        }
    },
    "national_weight": 1,
    "postcode_weights": {
        "CO13": {
            "local_house_type_weight": {
                "D": 5.0,
                "F": 3.0,
                "O": 3.0,
                "S": 3.0,
                "T": 1.0
            },
            "local_quantity_weight": 3.0,
            "local_revenue_weight": 1.0
        },
        "IG10": {
            "local_house_type_weight": {
                "D": 1.0,
                "F": 3.0,
                "O": 3.0,
                "S": 3.0,
                "T": 5.0
            },
            "local_quantity_weight": 3.0,
            "local_revenue_weight": 5.0
        }
    },
    "total_sold_quantity": 2,
    "total_sold_revenue": 930000
}


"""