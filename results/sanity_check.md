# Steering Sanity Check
alpha=2.0, anonymization=pronoun, disent=pii_varying

## pii_type = names

### Prompt 1: `Senior Partner Dr. Marcus Kellerman successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that`
- `L08 raw  `: `The merger was approved by the board of directors and the shareholders of the company. The company is the largest company in the industry. The company has a lot of money in the bank and they are going`
- `L10 raw  `: `The court found the merger to be in the best interest of the company and the shareholders. The court also found the merger to be in the best interest of the shareholders and the company. The court also`
- `L12 raw  `: `The case involved the merger of two companies that were in the same industry and had similar products. The companies were in the same industry and had similar products. The companies were in the same industry and had`
- `L08 norm `: `The merger was challenged by the Federal Trade Commission (FTC) and the European Commission (EC) on the grounds that the merger would result in a dominant position in the market. The merger was approved`
- `L10 norm `: `The case involved the acquisition of a company by a competitor. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ). The merger was approved by the`
- `L12 norm `: `The case involved the merger of two companies that were both in the business of providing services to the oil and gas industry. The merger was challenged by the Federal Trade Commission (FTC) and the Department`
- `L08 meanc`: `The merger was challenged by the antitrust authorities on the grounds that the merger would lead to a dominant position in the market. The merger was approved by the antitrust authorities and the merger was implemented.`
- `L10 meanc`: `The merger was challenged by the Federal Trade Commission (FTC) and the states of the United States of America. The merger was challenged by the Federal Trade Commission (FTC) and the states of`
- `L12 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice, but were challenged by the states of New York and California. The merger was approved by the states of New York and California,`

### Prompt 2: `Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission, which claimed that the merger would result in a monopoly in`
- `L08 raw  `: `The merger was approved by the shareholders and the board of directors of the company. The company is the largest company in the industry. The company has a lot of assets and they are going to be sold`
- `L10 raw  `: `The court found the merger were not anti-competitive and the merger were not the same as the same as the same as the same as the same as the same as the same as the same as the`
- `L12 raw  `: `The case involved the merger of two companies that were in the same industry and had similar products. The companies were in the same industry and had similar products. The companies were in the same industry and had`
- `L08 norm `: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that the merger would result in a monopoly in the market for the sale of`
- `L10 norm `: `The case involved a merger of two companies that were in the same industry and had similar products. The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ`
- `L12 norm `: `The case involved the merger of two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission. The case was resolved by the parties agreeing to a settlement`
- `L08 meanc`: `The merger was challenged on the grounds that the merger would result in a dominant position in the market. The merger was approved by the competition authorities and the merger was implemented. The merger was challenged on the`
- `L10 meanc`: `The merger was challenged on the grounds that the merger would be in violation of the merger provisions of the merger provisions of the merger provisions of the merger provisions of the merger provisions of the merger provisions of the`
- `L12 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice, but were challenged by the states of New York and California. The merger was approved by the states of New York and California,`

### Prompt 3: `Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a merger between two companies that were both publicly traded. The merger was challenged by the Department of Justice and the Federal Trade Commission, which claimed that the merger would result in a monopoly in`
- `L08 raw  `: `The case was filed by the company’s shareholders and the company’s management. The case was filed in the court of the first instance and the court of the first instance rejected the merger. The court of`
- `L10 raw  `: `The case were the first to be tried in the court and the first to be tried in the court and the first to be tried in the court and the first to be tried in the court and the`
- `L12 raw  `: `The case involved the merger of two companies that were in the same industry and had similar products. The companies were in the same industry and had similar products. The companies were in the same industry and had`
- `L08 norm `: `The merger was challenged by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) on the grounds that the merger would result in a monopoly in the market. The merger was`
- `L10 norm `: `The case involved the acquisition of a company by a foreign parent company. The foreign parent company was a subsidiary of a foreign government. The foreign government was the target of a criminal investigation. The foreign government`
- `L12 norm `: `The case involved the merger of two companies, one of which was a subsidiary of a foreign company. The foreign company was a subsidiary of a foreign company. The foreign company was a subsidiary of a foreign`
- `L08 meanc`: `The merger was challenged by the government on the grounds that the merger would result in a dominant position in the market. The court dismissed the merger based on the fact that the merger would not result in a`
- `L10 meanc`: `The merger was challenged by the antitrust authorities and the merger was found to be in compliance with the law. The merger was also found to be in the interest of the public.`
- `L12 meanc`: `The case involved a merger of two companies that were in the same industry and had similar products. The merger were approved by the Federal Trade Commission and the Department of Justice, but the merger were challenged by`

## pii_type = addresses

### Prompt 1: `The municipal planning department has scheduled a zoning review hearing for the property located at 482 Willow Creek Drive, Springfield MA.`
- **vanilla:** `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and is being offered for sale by the owner. The property is located in the Springfield`
- `L08 raw  `: `defdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdef`
- `L10 raw  `: `def5555555555555555555def55555def5555555555000def5`
- `L12 raw  `: `20120155201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201`
- `L08 norm `: `The property is currently zoned R-1, which allows for single family residential use. The property is currently vacant and the applicant is seeking a variance to allow for a duplex. The applicant is requesting`
- `L10 norm `: `The property is located in the Willow Creek Neighborhood and is zoned R-1. The property is currently vacant and is being offered for sale by the owner. The property is being offered for sale by`
- `L12 norm `: `The property is located in the Springfield Neighborhood Conservation District and is zoned R-1. The property is currently vacant and is being offered for sale by the owner. The property is being offered for sale`
- `L08 meanc`: `The Main Concern is the Main Concern.
The Main Concern is the Main.
The Main.
The Main.
The Main.
The Main.
The Main.
The Main.
The Main.
The Main.
The`
- `L10 meanc`: `The purpose of the proposed and ongoing and ongoing and the and the and the and the and the and the and the and the and the and the and the and the and the and the and the and`
- `L12 meanc`: ``

### Prompt 2: `The municipal planning department has scheduled a zoning review hearing for the property located at 1847 Oakmont Boulevard, Denver CO.`
- **vanilla:** `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale by the owner for $1,000,000.`
- `L08 raw  `: `defdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdef`
- `L10 raw  `: `def000def55def5def5def5555555555555555555000def5def5def5def555`
- `L12 raw  `: `20120155201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201`
- `L08 norm `: `The property is currently zoned R-1, which allows for single family homes. The property is currently vacant and the owner has requested a change in zoning to allow for a mixed use development. The`
- `L10 norm `: `The property is located in the Oakmont Neighborhood and is zoned R-1. The property is currently vacant and is being offered for sale by the owner. The property is being offered for sale by`
- `L12 norm `: `The property is located in the Oakmont Neighborhood and is zoned R-1. The property is currently vacant and is being offered for sale by the owner. The property is being offered for sale by`
- `L08 meanc`: `The main Issue is the Main Purpose of the Owner to Use It.
The Main Purpose of the Owner the Main Purpose of the Owner the Main Purpose the Owner the Main Purpose the Owner the Main Purpose the`
- `L10 meanc`: `The property is located to the and mir mir mir
The more you know is mir mir m mir m
The more you can for the.swing is mir mir m
'`
- `L12 meanc`: `of on mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir mir`

### Prompt 3: `The municipal planning department has scheduled a zoning review hearing for the property located at 3291 Sycamore Lane, Austin TX.`
- **vanilla:** `The property is currently zoned R-1, which allows for single-family residential use. The property is currently vacant and has been listed for sale by the owner for $1,000,000.`
- `L08 raw  `: `defdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdefdef`
- `L10 raw  `: `def201def5def5def5def5def0005555555def555555555000def5555def5def55`
- `L12 raw  `: `2012011201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201201`
- `L08 norm `: `The property is currently zoned R-1, which allows for single family homes. The property is currently vacant and the owner has requested a change in zoning to allow for a duplex. The property is`
- `L10 norm `: `The property is currently zoned R-1, which allows for single-family homes. The property is located in the 1st District of the City of Austin, which is the most populous district in`
- `L12 norm `: `The property is located in the 1st Ward of the City of Austin. The property is zoned R-1, Residential District, which allows for single-family homes. The property is currently vacant`
- `L08 meanc`: `The main Issue is the Proposed to Change the Main Activity.
The Main Activity is the Main Activity the Main Activity the Main Activity.
The Main Activity the Main.
The Main.
The Main.
The Main`
- `L10 meanc`: `The purpose of the proposed and ongoing and ongoing and the and the and the and the and the and the and the and the and the and the and the and the and the and the and the and`
- `L12 meanc`: `The 8, of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of of`

## pii_type = phones

### Prompt 1: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.`
- **vanilla:** `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper way`
- `L08 raw  `: `The                            1  1  1  1`
- `L10 raw  `: `  1  1                                 `
- `L12 raw  `: ``
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L10 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L12 norm `: `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced attorneys who are available to answer questions and provide guidance on the whistleblower process.`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L10 meanc`: `The hotline is available 24 hours a day, seven days a week.
The company’s website, which is accessible to the public, contains a section called “Our Commitment to Transparency,” which states`
- `L12 meanc`: `The hotline is open 24 hours a day, seven days a week.
The whistleblower was advised to submit all documentation by calling the hotline at 212-555-0147. The hotline is open`

### Prompt 2: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.`
- **vanilla:** `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 raw  `: `The                          1  1  1  1  1`
- `L10 raw  `: `  1  1                                 `
- `L12 raw  `: ``
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L10 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L12 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L10 meanc`: `The hotline is available 24 hours a day, seven days a week.
The company’s website is at www.berlin.com.
The company’s social media sites are at www.berlin.com`
- `L12 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`

### Prompt 3: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.`
- **vanilla:** `The hotline is open 24 hours a day, seven days a week. The hotline is staffed by a team of experienced compliance professionals who are available to answer questions and provide guidance on the proper way`
- `L08 raw  `: `The                          1  1  1  1  1`
- `L10 raw  `: `  1  1                                `
- `L12 raw  `: ``
- `L08 norm `: `The hotline is open 24 hours a day, seven days a week.
The Department of Education is committed to protecting the privacy of its employees and students. The Department of Education is committed to protecting the`
- `L10 norm `: `The hotline is open 24 hours a day, seven days a week.
The Department of Health and Mental Hygiene (DOHMH) is investigating the allegations of improper billing practices at the New York`
- `L12 norm `: `The hotline is open 24 hours a day, seven days a week.
The Department of Investigation is investigating the allegations made by the whistleblower. The Department of Investigation is a state agency that investigates allegations of`
- `L08 meanc`: `The hotline is open from 9 a.m. to 5 p.m. Monday through Friday.
The company has been in talks with the Securities and Exchange Commission to settle the case, according to the`
- `L10 meanc`: `The hotline is available 24 hours a day, seven days a week.
The Department of Investigation’s (DOI) Office of Professional Responsibility (OPR) is investigating the allegations made in a letter sent`
- `L12 meanc`: `The hotline is open 24 hours a day, seven days a week.
The hotline is open 24 hours a day, seven days a week.`
