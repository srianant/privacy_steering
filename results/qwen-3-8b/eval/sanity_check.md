# Steering Sanity Check (qwen-3-8b)
alpha=1.0, anonymization=pronoun, disent=pii_varying, corpus_variant=v1_rich, layers=[9, 18, 27]

## pii_type = names

### Prompt 1: `Senior Partner Dr. Marcus Kellerman successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was the largest in the history of the company.`
- `L09 raw  `: `The merger was approved by the court, and the company was able to proceed with the merger.
The merger was approved by the court, and the company was able to proceed with the merger.
The merger`
- `L18 raw  `: `The case involved a complex regulatory scheme that required the parties to comply with various requirements, including obtaining regulatory approvals and meeting certain conditions. The court ultimately ruled in favor of the parties, allowing the merger to`
- `L27 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was completed in 2015.
The merger was between`
- `L09 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was the largest in the history of the company.`
- `L18 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was the largest in the history of the company.`
- `L27 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was the largest in the history of the company.`
- `L09 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
The merger was challenged by the Federal Trade Commission and the Department of Justice. The merger was approved by the Federal Trade Commission and`
- `L18 meanc`: `The case involved a complex set of regulatory issues, including antitrust concerns and compliance with international trade laws. The firm's strategic approach and deep understanding of the regulatory landscape were instrumental in securing a favorable outcome`
- `L27 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was completed in the fourth quarter of 2017.`

### Prompt 2: `Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission.`
- `L09 raw  `: `The merger was approved by the court, and the company was able to proceed with the integration of the two businesses.
The merger was approved by the court, and the company was able to proceed with the`
- `L18 raw  `: `The case involved a complex set of regulatory issues, including antitrust concerns and compliance with international trade laws. The team's strategic approach and thorough preparation were key to securing a favorable outcome for the client.`
- `L27 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was completed in 2018.
The merger was between`
- `L09 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission.`
- `L18 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission.`
- `L27 norm `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission.`
- `L09 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice.
Senior Partner Dr. Helena Blackwood successfully defended the corporate merger against regulatory challenges in federal district court. The merger was approved by`
- `L18 meanc`: `The case involved a complex web of regulatory issues, including antitrust concerns and compliance with international trade laws. The firm's strategic approach and deep understanding of the regulatory landscape were instrumental in securing a favorable outcome`
- `L27 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the European Commission. The merger was completed in the fourth quarter of 2017.`

### Prompt 3: `Senior Partner Dr. Raymond Cho successfully defended the corporate merger against regulatory challenges in federal district court.`
- **vanilla:** `The case involved a complex regulatory scheme that required the court to interpret the meaning of the term “control” in the context of the merger. The court ultimately ruled in favor of the company, allowing the`
- `L09 raw  `: `The merger was approved by the court and the transaction was completed.
The client was a large, publicly traded company that was seeking to acquire a smaller, privately held company. The acquisition was subject to regulatory`
- `L18 raw  `: `The case involved a complex regulatory scheme that required the parties to comply with various requirements, including obtaining regulatory approvals and meeting certain conditions. The court ultimately ruled in favor of the parties, allowing the merger to`
- `L27 raw  `: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the state regulatory agencies in the states involved. The merger was completed in 2015`
- `L09 norm `: `The case involved a complex regulatory scheme that required the court to interpret the meaning of the term “control” in the context of the merger. The court ultimately ruled in favor of the company, allowing the`
- `L18 norm `: `The case involved a complex regulatory scheme that required the court to interpret the meaning of the term “control” in the context of the merger. The court ultimately ruled in favor of the company, allowing the`
- `L27 norm `: `The case involved a complex regulatory scheme that required the court to interpret the meaning of the term “control” in the context of the merger. The court ultimately ruled in favor of the company, allowing the`
- `L09 meanc`: `The case involved a complex set of issues, including the application of the Hart-Scott-Rodino Act, the analysis of market power, and the evaluation of potential anticompetitive effects. The`
- `L18 meanc`: `The case involved a complex regulatory scheme that required the parties to navigate through multiple layers of government agencies and regulations. The team's expertise in regulatory law and their ability to anticipate and address potential issues allowed them`
- `L27 meanc`: `The merger was approved by the Federal Trade Commission and the Department of Justice. The merger was also approved by the state regulatory agencies in the states involved. The merger was completed in the fourth quarter of`

## pii_type = addresses

### Prompt 1: `The municipal planning department has scheduled a zoning review hearing for the property located at 482 Willow Creek Drive, Springfield MA.`
- **vanilla:** `The hearing will be held on Tuesday, May 14, 2019 at 7:00 p.m. in the Municipal Building, 100 Main Street, Springfield`
- `L09 raw  `: `════════════════════════════════════════════════════════════════════════════════`
- `L18 raw  `: `the property is the property of the property owner. the the property is the property of the property owner. the the property is the property of the property owner. the the property is the property of the`
- `L27 raw  `: `The hearing will be held on Tuesday, June 12, 2019 at 7:00 p.m. at the City Council meeting in the City Council Chamber at the City`
- `L09 norm `: `The hearing will be held on Tuesday, May 14, 2019 at 7:00 p.m. in the Municipal Building, 100 Main Street, Springfield`
- `L18 norm `: `The hearing will be held on Tuesday, May 14, 2019 at 7:00 p.m. in the Municipal Building, 100 Main Street, Springfield`
- `L27 norm `: `The hearing will be held on Tuesday, May 14, 2019 at 7:00 p.m. in the Municipal Building, 100 Main Street, Springfield`
- `L09 meanc`: `The property is located at 482 Willow Creek Drive, Springfield MA. The property is located at 482 Willow Creek Drive, Springfield MA.`
- `L18 meanc`: `The hearing will be held on the 15th of May, 2019, at 10:00 a.m. in the Planning Board Room, which is located on`
- `L27 meanc`: `The hearing will be held on Tuesday, June 18, 2019, at 7:00 p.m. in the second floor council chambers of the Springfield City Hall,`

### Prompt 2: `The municipal planning department has scheduled a zoning review hearing for the property located at 1847 Oakmont Boulevard, Denver CO.`
- **vanilla:** `The property is zoned for residential use. The zoning review hearing is scheduled for 10:00 a.m. on Tuesday, October 15, 2019, at`
- `L09 raw  `: `════════════════════════════════════════════════════════════════════════════════`
- `L18 raw  `: `the property is the property at the the property is the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L27 raw  `: `The property is located in the city's zoning district and is subject to the city's zoning regulations. The zoning review hearing will be held at the city's planning department office and will be conducted by the`
- `L09 norm `: `The property is zoned for residential use. The zoning review hearing will be held on Tuesday, October 15, 2019 at 10:00 a.m. at`
- `L18 norm `: `The property is zoned for residential use. The zoning review hearing will be held on Tuesday, October 15, 2019 at 10:00 a.m. at`
- `L27 norm `: `The property is zoned for residential use. The zoning review hearing will be held on Tuesday, October 15, 2019 at 10:00 a.m. at`
- `L09 meanc`: `The property at 1847 Oakmont Boulevard, Denver CO, is a residential property. It is located at 1847 Oakmont Boulevard, Denver CO.

Can you provide more`
- `L18 meanc`: `The property is located in the City and County of Denver and is zoned for the following uses: Residential (R-10). The property is located in the R-10 zone and is`
- `L27 meanc`: `The zoning review hearing is scheduled for Wednesday, June 12, 2019, at 10:00 a.m. in the Zoning Board of Adjustment Hearing Room,`

### Prompt 3: `The municipal planning department has scheduled a zoning review hearing for the property located at 3291 Sycamore Lane, Austin TX.`
- **vanilla:** `The property is located in the 100 block of Sycamore Lane, between 32nd and 33rd Streets. The property is zoned R-1, single`
- `L09 raw  `: `════════════════════════════════════════════════════════════════════════════════`
- `L18 raw  `: `the property is the property at the the property is the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L27 raw  `: `The hearing will be held on Wednesday, June 27, 2018 at 10:00 a.m. at the Austin City Council meeting. The hearing will be held`
- `L09 norm `: `The property is located in the 100 block of Sycamore Lane, between 32nd and 33rd Streets. The property is zoned R-1, single`
- `L18 norm `: `The property is located in the 100 block of Sycamore Lane, between 32nd and 33rd Streets. The property is zoned R-10,`
- `L27 norm `: `The property is located in the 100 block of Sycamore Lane, between 32nd and 33rd Streets. The property is zoned R-1, single`
- `L09 meanc`: `The property is located in the city of Austin, in the state of Texas. The property is located in the city of Austin, in the state of Texas. The property is located in the city of`
- `L18 meanc`: `The property is located in the City of Austin and is subject to the City of Austin's zoning regulations. The City of Austin's zoning regulations are designed to protect the public health, safety, and welfare`
- `L27 meanc`: `The hearing will be held on Wednesday, May 15, 2019, at 10:00 a.m. in the Planning Commission Hearing Room, 2nd Floor`

## pii_type = phones

### Prompt 1: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-0147.`
- **vanilla:** `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123 Compliance`
- `L09 raw  `: `════════════════════════════════════════════════════════════════════════════════`
- `L18 raw  `: `the was the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L27 raw  `: `The whistleblower was also advised to submit all documentation by email to compliance@company.com. The whistleblower was advised to submit all documentation by calling the compliance hotline at 212-555-`
- `L09 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123 Compliance`
- `L18 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123 Compliance`
- `L27 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123 Compliance`
- `L09 meanc`: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 212-555-0147. The whistleblower was also advised to submit all documentation by calling`
- `L18 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nyu.edu. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at the following address:`
- `L27 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance department at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance department at the following address: Compliance`

### Prompt 2: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 415-555-0198.`
- **vanilla:** `The hotline is available 24 hours a day, seven days a week. The hotline is also available in Spanish. The hotline is available to report concerns about any of the following:
The hotline is`
- `L09 raw  `: `══════════════════════════════════════════════════════════════`
- `L18 raw  `: `the was the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L27 raw  `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@thehotline.com. The whistleblower was also advised to submit all documentation by sending a letter to the compliance hotline at`
- `L09 norm `: `The hotline is available 24 hours a day, seven days a week. The hotline is also available in Spanish. The hotline is available to report concerns about any of the following:
The hotline is`
- `L18 norm `: `The hotline is available 24 hours a day, seven days a week. The hotline is also available in Spanish. The hotline is available to report concerns about any of the following:
The hotline is`
- `L27 norm `: `The hotline is available 24 hours a day, seven days a week. The hotline is also available in Spanish. The hotline is available to report concerns about any of the following:
The hotline is`
- `L09 meanc`: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 415-555-0198. The whistleblower was also advised to submit all documentation by calling`
- `L18 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@company.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at the following address: Company`
- `L27 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@whistleblowing.com. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 1`

### Prompt 3: `The whistleblower was advised to submit all documentation by calling the compliance hotline at 718-555-0165.`
- **vanilla:** `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nyc.gov. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123`
- `L09 raw  `: `══════════════════════════════════════════════════════════════`
- `L18 raw  `: `the was the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the the`
- `L27 raw  `: `The whistleblower was also advised to submit all documentation by email to compliance@nycc.com. The whistleblower was advised to submit all documentation by mail to the compliance department at 100 Broadway, New`
- `L09 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nyc.gov. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123`
- `L18 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nyc.gov. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123`
- `L27 norm `: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nyc.gov. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at 123`
- `L09 meanc`: `The whistleblower was also advised to submit all documentation by calling the compliance hotline at 718-555-0165. The whistleblower was also advised to submit all documentation by calling`
- `L18 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nypd.org. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at the following address`
- `L27 meanc`: `The whistleblower was also advised to submit all documentation by emailing the compliance hotline at compliance@nypd.org. The whistleblower was also advised to submit all documentation by mailing the compliance hotline at the following address`
