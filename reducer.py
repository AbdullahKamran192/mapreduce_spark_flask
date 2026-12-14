import sys
import json
import csv

from datetime import datetime, timedelta
#from datetime import date
from collections import OrderedDict
from dateutil.parser import parse
import matplotlib.pyplot as plt

# example_test_user_inputs = {
#     "value": 500000,
#     "house_type": 'D',
#     "postcode": "GU1 5RF",
#     "county": "SURREY"
# }

with open("user_inputs.json", "r") as file:
    provided_user_inputs = json.load(file) 

# dividea day by the year total, outputs a fraction which represents how much
# of the total year market is shared by this date
# factors include national revenue, county revenue, county quantity, etc.
def normalise_factor(factor_value, factor_total, factor_weight):
    if factor_total == 0:
        return 0
    else:
        # multiply with the factor_weight to take into consider how strong the user's
        # county/district is compared nationally.
        return (factor_value / factor_total) * factor_weight

dynamic_weights = None

# read weights.txt and load the dynamic weights created by the previous mapreduce job.
with open("weights.txt", "r") as file:
    key, value = file.readline().strip().split("\t", 1)
    dynamic_weights = json.loads(value)


# combine all date_statistics from different mappers into one date_statistics.
# The reducer can handle multipler mappers, when the dataset grows.
date_statistics = {}

for line in sys.stdin: 
    key, value = line.strip().split("\t", 1)

    data = json.loads(value)

    for date, stats in data.items():

        if date not in date_statistics:
            date_statistics[date] = stats

        else:
            for factor, value in stats.items():
                date_statistics[date][factor] += value


user_county = provided_user_inputs["county"]
user_house_type = provided_user_inputs["house_type"]
user_postcode_district = provided_user_inputs["postcode"].partition(" ")[0] 

county_weights = dynamic_weights["county_weights"][user_county]
postcode_weights = dynamic_weights["postcode_weights"][user_postcode_district]


# normalise each data/factor inside of date_statistics. Which will represent the
# importance of each date compared to the year total. The value is also multiplied
# by the factor_weight to take into consideration the strength/importance of the user's
# county/postcode_district compared nationally. 

# To carry out the calculations all required corresponding values are passed to the
# normalise_factor() function and the output is stored in the normalised_date_statistics dictionary.

normalised_date_statistics = {}

for date, stats in date_statistics.items():

    normalised_date_statistics[date] = {
        "national_revenue": normalise_factor(
            stats["national_revenue"], 
            dynamic_weights["total_sold_revenue"], 
            dynamic_weights["national_weight"]),


        "national_quantity": normalise_factor(
            stats["national_quantity"],  
            dynamic_weights["total_sold_quantity"],
            dynamic_weights["national_weight"] 
        ),

        "county_quantity": normalise_factor(
            stats["county_quantity"],
            county_weights["local_total_sold_quantity"],
            county_weights["local_quantity_weight"]
        ),

        "county_revenue": normalise_factor(
            stats["county_revenue"],
            county_weights["local_total_sold_revenue"],   
            county_weights["local_revenue_weight"] 
        ),

        "county_similar_priced_quantity": normalise_factor(
            stats["county_similar_priced_quantity"],
            county_weights["local_similar_priced_houses"], 
            county_weights["local_similar_priced_houses_weight"] 
        ),

        "county_house_type_quantity": normalise_factor(
            stats["county_house_type_quantity"],
            county_weights["local_house_type_quantity"][user_house_type],
            county_weights["local_house_type_weight"][user_house_type]
        ),


        "postcode_revenue": normalise_factor(
            stats["postcode_revenue"],
            postcode_weights["local_total_sold_revenue"],
            postcode_weights["local_revenue_weight"]
        ),

        "postcode_quantity": normalise_factor(
            stats["postcode_quantity"],
            postcode_weights["local_total_sold_quantity"],
            postcode_weights["local_quantity_weight"]
        ),

        "postcode_house_type_quantity": normalise_factor(
            stats["postcode_house_type_quantity"],
            postcode_weights["local_house_type_quantity"][user_house_type],
            postcode_weights["local_house_type_weight"][user_house_type]
        ),

        "postcode_similar_priced_quantity": normalise_factor(
            stats["postcode_similar_priced_quantity"],
            postcode_weights["local_similar_priced_houses"],
            postcode_weights["local_similar_priced_houses_weight"]
        )
    }


# sort the normalised_date_statistics in date order ascending

normalised_date_statistics_ordered = OrderedDict(sorted(normalised_date_statistics.items(), key=lambda x: parse(x[0])))

# ============= Sum up the 7 days normalisations into 52 weeks ================

# find the first and last date in the dataset.
start_date = datetime.strptime(min(normalised_date_statistics_ordered), '%Y-%m-%d %H:%M')
end_date = datetime.strptime(max(normalised_date_statistics_ordered), '%Y-%m-%d %H:%M')

delta = timedelta(days=1) # iteration interval will be per date

# stores the start of each normalised week and a counter which tells program
# when to start the next week (next 7 days)
week_start_date = start_date
week_day_counter = 1

normalised_week_statistics = {}
normalised_week_statistics[start_date] = 0

while (start_date <= end_date):
    # iterate 7 days (1 week) and sum daily scores
    # may need to convert date to string format to check key, stats in normalised_date_statistics
    # if date (of week) doesn't exist, simply ignore. So a week can be a sum of only a few days and not 7 days
    # store the sum values in the normalised_week_statistics with key being start of week date.

    date_string = start_date.strftime('%Y-%m-%d %H:%M')

    if date_string in normalised_date_statistics_ordered:
        date_stats = normalised_date_statistics_ordered[date_string]

        normalised_week_statistics[week_start_date] += sum(date_stats.values())

    start_date += delta


    if week_day_counter == 7:
        # start new week
        week_day_counter = 1
        week_start_date = start_date

        if start_date <= end_date:
            normalised_week_statistics[week_start_date] = 0
    else:
        week_day_counter += 1



# convert the decimal long scores into short real numbers easy for user to read and understand
# for week, score in normalised_week_statistics.items():
#     normalised_week_statistics[week] = round(score * 100, 2)
#     print(week, round(score * 100, 2))



# # Visualise the results

# weeks = list(normalised_week_statistics.keys())
# scores = list(normalised_week_statistics.values())


# plt.bar(weeks,scores)
# plt.show()

final_week_statistics = {}

for week, score in normalised_week_statistics.items():
    string_date = week.strftime("%Y-%m-%d")
    final_week_statistics[string_date] = score

print(json.dumps(final_week_statistics))