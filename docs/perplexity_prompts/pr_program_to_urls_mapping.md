Alright, it's time for fun task for you. The task and it's expected output is as below.

Task: Dig deeper into web and find out the relevant URLs for each Pr program that you generate which I've stored in a attached file. These URLs should cover 5 Major aspects of each PR programs as below.
1. General program information
2. Eligibility criteria and who can apply
3. Required immigration forms and documents
4. Application process and fees
5. Program status and timelines

Constraints: 
1. Only consider official federal or provincial government websites.
2. Make sure you put 1000% efforts and research capability to find 100% relevant URLs for above listed aspects.
3. Do not add any additional URLs which are not relevant to the specific PR program. 
4. Final output should be in JSON format where PR program is key and list of URLs of each PR Program is value associated with key and append each Pr program in the same JSON. Refer below example to construct final output.

Example: 
{
    "Canadian Experience Class (CEC)": [
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/who-can-apply/canadian-experience-class.html", # General Information
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/documents.html#wb-cont", # Required Documents
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/create-profile.html#wb-cont", # How to create profile
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/apply-permanent-residence.html#wb-cont", # Apply for Permenant residence
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/after-apply.html#wb-cont", # What to expect after application
        "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/application-approved.html#wb-cont" # What to expect if application is approved
    ],
    # Another PR program as key and it's relevant URLs in list
}

Purpose: If you put your 100% and generate best output, it will help to pass these relevant URLs to web scraper to scrap data from these pages.

Let me know if you've any questions before starting the task!!

--------------------------------------------------------------

I understand the task clearly. Before I start this comprehensive research to find the most relevant official URLs for each of the 82 active PR programs, I have a few clarifying questions to ensure I deliver the best output:

1. **URL Priority within each category**: For the 5 major aspects you listed, should I:
   - Always try to find all 5 aspects for each program (ideal but may not exist for all), or
   - Include only the most critical/official pages available for each program?
   - Should I list URLs in the order of the 5 aspects you mentioned, or in order of importance?

2. **Program-specific variations**: Some programs have multiple streams/pathways (e.g., OINP has 8 different streams currently active). Should I:
   - Find one set of URLs covering all streams together, or
   - Create separate entries for each stream (which would expand the JSON significantly)?

3. **Provincial vs Federal URLs**: For PNP programs, should I prioritize:
   - Official provincial government sites (e.g., ontario.ca, welcomebc.ca) exclusively, or
   - Also include relevant IRCC federal pages that explain PNP concepts if provincial pages are insufficient?

4. **URL specificity**: Should I include:
   - Direct links to specific forms/documents pages, or
   - Higher-level program overview pages that contain links to forms?

5. **English-only or bilingual**: All URLs in English, or should I also capture French versions where available (e.g., Quebec programs)?

Please clarify these before I begin the full research push. Once confirmed, I'll conduct exhaustive research across federal and provincial government sites to generate the comprehensive JSON mapping.

---------------------------------------------------------------

Below is the clarification to your questions.

1. Try your best to find the URLs for 5 major aspect only from the official pages and list them in order of importance, if you can't find all just add comment in the JSON in each list of URLs so, I can manually try by myself later to find it. 

2. I would like to create separate entries for each stream as each program can have separate requirements so, better to create it separately.

3. Sure feel free to combine only the relevant IRCC federal pages along with the provincial government sites.

4. Only include higher-level program overview pages that contain links to forms.

5. Let's focus on building English only chat functionality right now so, please only include English only URLs.

---------------------------------------------------------------
