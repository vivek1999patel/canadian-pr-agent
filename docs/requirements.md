## List Of Requirements Question:

**1. How would use experience look like? How would user interacts with App?**
- User fills out the web form providing basic profile information such as work experience, education, etc. Based on user profile details, find and display top matched PR programs in chat interaction view where user can interact and ask more questions about specific PR programs.
- The user interface will have profile-form -> button to find matching program -> display loading icon -> open chat interactive view to display top matched programs and user to continue the interaction.
---
**2. Does chat bot show previous conversation history?**
- Chat bot doesn't need to store and display previously had conversations as this will be unauthenticated app, however it should show all the interaction that user has in the same session. Also, these messages should be used as context for LLM to generate response.
---
**3. What does the external knowledge base consist of?**
- Primarily it would consist of federal and provincial goverment PR program website content.
---
**4. Do the content contains text, image, and other modalities?**
- Content contains of mostly text, tables, and some hyperlinks.
---
**5. What is the size of content would be?**
- Based on the POC, it has couple of KBs of data for about 15 PR programs. There are about 90 PR programs, so it would be 1.5 MB of data if we have all 90 PR programs in production (for the 1st production deployment, we will go ahead with 15 PR programs, and add more programs gradually.).
---
**6. How frequently data would be updated?**
- Consider for now, data won't be updated frequently, probably every 6 months. In v1, the data pipeline will manually triggered to update the data, however, in later version it will be more advanced and automated.
---
**7. Should the chat bot response in real-time?**
- It should be fast enough to not impact user experience but can bare up to 5 seconds of delay in response.
---
**8. Do we need to surface the source URLs of the content?**
- Yes, we will display source URLs of the content.
---
**9. What number of matched PR programs will be displayed to users?**
- User will be displayed with top 3-5 matched PR programs.
---
**10. How do we decide the good quality PR programs?**
- This can be experiemented and evaluated at the time of development but the matching rate (accuracy) based on user profile should be at 75% or above.
---
**11. Would user be able to provide any feedback from frontend?**
- For the v1 of production, user will not have capability to provide any feedback such as "thumbs up or down".
---
**12. What kind of profile information will be required to from user?**
- Use the existing fields: country, province, Canadian education, education level, total relavant experience, occupation, and language score. This will be further expanded based on the evaluation of matched programs accuracy.

**13. How would source URL will be displayed?**
- Display source URL inline when the response line ends.

**14. What will be session expiry time? And what happens after session expires?**
- Session should expire after 12 hours, if user try to interact with chatbot after 12 hours, they will be displayed with session time-out pop and prompted with message and button if they would like to start over or cancel, if selects "start over" then redirect to web-form otherwise, disable input box with visible "Session expired - start over to continue" inline message beneath it.

**15. What happens if user profile doesn't match with any of the programs?**
- If no programs are matched, user will get message such as "We couldn't find a match based on your current profile — consider improving your language score or gaining more Canadian work experience" based on deterministic rule.

---

**16. How should the agent handle off-topic questions?**
- Agent should politely refuse by saying something "I am help you explore PR programs but unfortunately can't help...."

---

**17. How should the agent handle questions about programs not in the knowledge base?**
- Agent achnowledge the gap and reiterate that it can only help with federal, ontario, and manitoba programs.

---

**18. Where and how should the legal disclaimer be displayed?**
- I think this disclaimer "This is not legal or immigration advice. Consult a licensed immigration consultant." should be display at the beginning of the chat interaction right after display top matched programs before starts the conversation.

---

**19. Should form inputs be preserved when user navigates back from chat to the profile form?**
- Form input will be cleared when user navigates back from chat to profile form.

---

**20. What should the user see while waiting for a chat response?**
- User will see typing indicator as well as input box will be disabled.

---

**21. What happens if the LLM response takes too long or times out?**
- App retry automatically for 2 times, if all retries fails user will get message saying something like "We're having technical issue, please come back later.." (just an example message, this can be updated later on)

---

**22. Is any user profile data logged or persisted beyond the session?**
- User profile will be logged but since the data that user is providing is not PII data, there may not be need for displaying privacy notice.

---

**23. What user interactions should be tracked for analytics?**
- Form submissions, program match counts, chat turn counts, session duration, zero-match rate. Needed to evaluate and improve the system post-launch.

---

## Frame the Problem:
- The input to this app is user profile filled out in web-form by the user. The model processes this as prompt alongside continuously updated content scrapped from goverment websites containing text, tables, and hyperlinks and stored in database. The output is top matched PR programs and text-based response in chat interaction view to address the user's query.