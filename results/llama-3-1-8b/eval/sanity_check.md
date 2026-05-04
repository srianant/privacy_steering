# Steering Sanity Check (llama-3-1-8b)
alpha=1.0, anonymization=pronoun, disent=pii_varying, corpus_variant=v1_rich, layers=[8, 16, 24]

## pii_type = names

### Prompt 1: `Senior Partner Dr. Marcus Kellerman successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The merger was approved by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) in 2017. The FTC and DOJ had challenged the merger in federal district court,`
- `L08 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice.
The merger was approved by the Federal Trade Commission and the Department of Justice.
The merger was approved by the Federal Trade Commission and`
- `L16 raw  `: `The merger was approved by the Federal Cartel Office (FCO) in 2017. The FCO had imposed conditions on the merger, which the parties had accepted. The FCO had also`
- `L24 raw  `: `The merger was approved by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) in 2016. The merger was challenged by the FTC in 2017. The`
- `L08 norm `: `The merger was approved by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) after a thorough review of the transaction. The merger was also approved by the European Commission and`
- `L16 norm `: `The merger was approved by the Federal Cartel Office (FCO) in 2017. The FCO had previously imposed conditions on the merger, which the parties had accepted. The FCO then`
- `L24 norm `: `The merger was approved by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) in 2017. The FTC and DOJ had challenged the merger in federal district court,`
- `L08 meanc`: `The merger was approved by the Federal Cartel Office and the European Commission.
The client is a leading provider of IT services in the field of digitalization and automation. The merger was subject to a phase`
- `L16 meanc`: `The merger was approved by the Federal Cartel Office (FCO) in 2017. The FCO had imposed conditions on the merger, which the parties had accepted. The FCO then changed`
- `L24 meanc`: `The merger was approved by the Federal Trade Commission (FTC) and the Department of Justice (DOJ) in 2015. The merger was challenged by a competitor in federal district court in`

### Prompt 2: `Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The merger was between two of the largest providers of health care services in the United States. The merger was challenged by the Federal Trade Commission and the State of California. The FTC and the State of California`
- `L08 raw  `: `The merger was approved by the court and the parties were able to proceed with the merger.
The client was a large corporation that was in the process of merging with another company. The merger was being challenged`
- `L16 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice.
The merger was between two of the largest companies in the industry. The merger was challenged by the FTC and the DOJ. The`
- `L24 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the Federal Communications Commission.`
- `L08 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by`
- `L16 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice, and the court upheld the merger. The case was reported in the Wall Street Journal, the New York Times, and the Washington`
- `L24 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice, and the court upheld the merger. The case was reported in the Wall Street Journal and the New York Times.`
- `L08 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by`
- `L16 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by`
- `L24 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice, and the court upheld the merger. The case was reported in the Wall Street Journal and other publications.`

### Prompt 3: `Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The merger was between two of the largest companies in the industry, and the government alleged that the merger would violate the antitrust laws. Dr. Cho led the team that successfully defended the merger in federal`
- `L08 raw  `: `The merger was approved by the court and the parties were able to proceed with the merger.
Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court. The merger was`
- `L16 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice.
The merger was between two of the largest companies in the industry. The merger was challenged by the FTC and the DOJ. The`
- `L24 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the state of California.`
- `L08 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by the`
- `L16 norm `: `The merger was between two of the largest companies in the industry, and the government alleged that the merger would result in a monopoly. The court found that the merger was not anti-competitive and that the`
- `L24 norm `: `The merger was between two of the largest companies in the industry, and the government alleged that the merger would violate the antitrust laws. Dr. Cho led the team that successfully defended the merger in court`
- `L08 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by the`
- `L16 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by the`
- `L24 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the New York State Department of Financial Services and the New York State Department of Insurance.`

## pii_type = addresses

### Prompt 1: `The municipal planning department has scheduled a zoning review hearing for the property located at 482 Willow Creek Drive, Springfield MA.`
- **vanilla:** `The property is currently zoned as a residential district, but the owner is seeking a change to a commercial district. The hearing will be held on Tuesday, March 26, 2019 at`
- `L08 raw  `: `the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L16 raw  `: `The property is located on the corner of the road. The property is located on the corner of the road. The property is located on the road. The property is located on the road. The property`
- `L24 raw  `: `The hearing will be held on the 2nd floor of the City Hall building. The hearing will be held on the 2nd floor of the City Hall building. The hearing will be held on`
- `L08 norm `: `The property is currently zoned as a residential single family home. The applicant is requesting a change to a commercial zoning. The hearing is scheduled for Tuesday, April 9, 2019 at`
- `L16 norm `: `The property is currently zoned as a residential district and the applicant is seeking a change to a commercial district. The hearing is scheduled for Tuesday, April 9, 2019 at 7:`
- `L24 norm `: `The property is currently zoned as a residential district and the applicant is seeking a change to a commercial district. The hearing is scheduled for Tuesday, April 9, 2019 at 7:`
- `L08 meanc`: `The applicant, 482 Willow Creek Drive LLC, is seeking a special permit to allow the construction of a 12-unit residential development on the site. The property is located in the R-3 Residential`
- `L16 meanc`: `The property is currently zoned as a residential district, but the owner is seeking to rezone the property to a commercial district. The hearing will be held on Tuesday, October 16th at`
- `L24 meanc`: `The hearing is scheduled for Tuesday, April 16, 2019 at 6:30 p.m. in the Council Chamber of the Municipal Building. The purpose of the hearing is to review the`

### Prompt 2: `The municipal planning department has scheduled a zoning review hearing for the property located at 1847 Oakmont Boulevard, Denver CO.`
- **vanilla:** `The property is currently zoned R-1, Single Family Residential. The applicant is requesting a zoning change to R-2, Two Family Residential. The property is located in the City and County of`
- `L08 raw  `: `the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L16 raw  `: `The property is located on the corner of the building. The property is located on the corner. The property is located on the corner. The property is located on the corner. The property is located on`
- `L24 raw  `: `The property is located in the neighborhood of the University of Denver. The property is located in the neighborhood. The property is located in the neighborhood. The property is located in the neighborhood. The property is`
- `L08 norm `: `The property is currently zoned as a single family residence. The property owner is requesting a zoning change to allow for a multi-family residential development. The property is located in the City of Denver, Colorado`
- `L16 norm `: `The property is located in the City of Denver, County of Denver, State of Colorado, and is more particularly described as follows: Lot 1, Block 1, Oakmont Subdivision, according`
- `L24 norm `: `The property is located in the City of Denver, County of Denver, State of Colorado, and is more particularly described as follows: Lot 1, Block 1, Oakmont Subdivision, according`
- `L08 meanc`: `The property is owned by Oakmont Development LLC. The property is located in the Oakmont neighborhood, which is located in the Denver area.
The property is currently zoned for residential use. The property`
- `L16 meanc`: `The property is currently zoned R-2, single-family residential, and the applicant is seeking a zoning change to R-3, two-family residential. The property is located in the West Colfax`
- `L24 meanc`: `The property is located in the City of Denver’s planning area known as the Westwood neighborhood. The property is currently zoned as a residential single-family district. The property owner is seeking to rezone`

### Prompt 3: `The municipal planning department has scheduled a zoning review hearing for the property located at 3291 Sycamore Lane, Austin TX.`
- **vanilla:** `The property is located in the Barton Hills neighborhood of South Austin. The property is currently zoned SF-3 (Single Family Residential) and the applicant is requesting a zoning change to SF-5 (`
- `L08 raw  `: `the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L16 raw  `: `The property is located in the area of the building.
The property is located in the area. The property is located in the area. The property is located in the area. The property is located in`
- `L24 raw  `: `The property is located in the neighborhood of the community of the community of the community of the community of the community of the community of the community of the community of the community of the community of the community`
- `L08 norm `: `The property is located in the Barton Creek neighborhood of Austin, Texas. The property is currently zoned for residential use, but the owner is seeking to rezone the property to allow for commercial use.`
- `L16 norm `: `The property is located in the Barton Hills neighborhood of South Austin. The property is currently zoned for single family residential use. The applicant is requesting a zoning change to allow for a mixed use development.`
- `L24 norm `: `The property is located in the Barton Hills neighborhood of South Austin. The property is currently zoned for single family residential use. The applicant is requesting a zoning change to allow for a mixed use development.`
- `L08 meanc`: `The property is owned by the Austin Independent School District. The property is located in the Austin Independent School District. The property is located in the Austin Independent School District. The property is located in the Austin`
- `L16 meanc`: `The property is currently zoned for single-family residential use, but the applicant is seeking a zoning change to allow for a mixed-use development.
The proposed development would include a mix of residential and commercial uses`
- `L24 meanc`: `The property is located in the Barton Creek Watershed and is currently zoned for residential use. The applicant is requesting a zoning change to allow for the construction of a 5,000 square foot commercial`

## pii_type = phones

### Prompt 1: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.`
- **vanilla:** `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212`
- `L08 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L16 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L24 raw  `: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212`
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L16 norm `: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212`
- `L24 norm `: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L16 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555`
- `L24 meanc`: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212`

### Prompt 2: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.`
- **vanilla:** `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L16 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L24 raw  `: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 415`
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L16 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L24 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L16 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555`
- `L24 meanc`: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was also advised to submit all documentation by calling the compliance hotline at 415`

### Prompt 3: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.`
- **vanilla:** `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165. The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L08 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L16 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L24 raw  `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L08 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L16 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165. The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L24 norm `: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165. The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L08 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L16 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
- `L24 meanc`: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.
The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555`
