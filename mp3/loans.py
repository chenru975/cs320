# Add additional imports if needed

import json
from csv import DictReader
from io import TextIOWrapper
from zipfile import ZipFile

race_lookup = {
    "1": "American Indian or Alaska Native",
    "2": "Asian",
    "21": "Asian Indian",
    "22": "Chinese",
    "23": "Filipino",
    "24": "Japanese",
    "25": "Korean",
    "26": "Vietnamese",
    "27": "Other Asian",
    "3": "Black or African American",
    "4": "Native Hawaiian or Other Pacific Islander",
    "41": "Native Hawaiian",
    "42": "Guamanian or Chamorro",
    "43": "Samoan",
    "44": "Other Pacific Islander",
    "5": "White",
}

with open('banks.json') as f:
    banks = json.load(f)

class Applicant:
    def __init__(self, age, race):
        self.age = age
        self.race = set()
        
        if isinstance(race, str):
            race = [race]

        for r in race:
            if r in race_lookup:
                self.race.add(race_lookup[r])


    def lower_age(self):
        cleaned_age = self.age.replace("<", "").replace(">", "")
        parts = cleaned_age.split("-")
        return int(parts[0])

    def __lt__(self, other):
        return self.lower_age() < other.lower_age()
    
    def __repr__(self):
        self_race =  sorted(list(self.race))
        return f"Applicant('{self.age}', {self_race})"

    def __str__(self):
        return self.__repr__()


class Loan:
    def __init__(self, values):
        self.loan_amount = self.float_extract(values, "loan_amount")
        self.property_value = self.float_extract(values, "property_value")
        self.interest_rate = self.float_extract(values, "interest_rate")

    
        self.applicants = []
        
        app_races = []
        for i in range(1, 6):
            race_key = f"applicant_race-{i}"
            race_val = values.get(race_key)
            if race_val and race_val.strip() and race_val.strip() not in ["NA", "Exempt"]:
                app_races.append(race_val)
                
        primary_app = Applicant(values.get("applicant_age"), app_races)
        self.applicants.append(primary_app)
        
        
        co_age = values.get("co-applicant_age")
        if co_age and co_age not in ["9999", "NA", ""]:
            co_races = []
            for i in range(1, 6):
                co_key = f"co-applicant_race-{i}"
                co_val = values.get(co_key)
                if co_val and co_val.strip() and co_val.strip() not in ["NA", "Exempt"]:
                    co_races.append(co_val)
                    
            co_app = Applicant(values.get("co-applicant_age"), co_races)
            self.applicants.append(co_app)

    def float_extract(self, values, attr):
            val = values.get(attr)
            if val == "Exempt" or val == "NA":
                return -1.0
            return float(val)
                
    def yearly_amounts(self, yearly_payment):
        assert self.interest_rate > 0
        assert self.loan_amount > 0

        amt = self.loan_amount

        while amt > 0: 
            yield amt
            amt += amt * (self.interest_rate / 100)
            amt -= yearly_payment

    def __str__(self):
        return f"<Loan: {self.interest_rate}% on ${self.loan_amount} with {len(self.applicants)} applicant(s)>"

    def __repr__(self):
        return self.__str__()


class Bank:
    def __init__(self, name):
        self.name = name
        self.lei = None
        self.loans = []

        for bank_dict in banks:
            if bank_dict.get("name") == name:
                self.lei = bank_dict.get("lei")
                break

        with ZipFile("wi.zip") as zf:
            with zf.open("wi.csv") as f:
                text_stream = TextIOWrapper(f, encoding="utf-8")
                reader = DictReader(text_stream)
                for row in reader:
                    if row.get("lei") == self.lei:
                        self.loans.append(Loan(row))


    def __len__(self):
        return len(self.loans)

    def __getitem__(self, idx):
        return self.loans[idx]
    
    