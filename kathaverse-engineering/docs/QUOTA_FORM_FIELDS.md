# YouTube API Audit and Quota Extension Form: what to type in each field

Sign in to the form with: trendyrocks23@gmail.com (owner of Cloud project 526642194104). This is correct even though the Kathaverse channel is on another account.

## Section 1: Request Type
- Select the reason for your request: Complete a compliance audit to request for additional quota

## Section 2: Organization and Contact Information
- Are you applying: As an individual user
- Your Full Legal Name: Ravindra Kasukurthi
- Your Organization's Legal Name: self
- Parent Company Name: self
- Your Organization's Primary Website: https://www.youtube.com/@Kathaversetvstudio
- Country: India
- Street Address: 303, 3rd floor, Bhavanam Mansion, Yellareddyguda
- City: Hyderabad
- State/Province: Telangana
- Postal Code: 500073
- Category: Media and Entertainment
- Organization Size / Type: Independent Developer/Sole Proprietor
- Primary Contact Name: Ravindra Kasukurthi
- Primary Contact Email: trendyrocks23@gmail.com
- Primary Technical Contact: tick "Same as Primary Contact"
- Primary Business Contact: tick "Same as Primary Contact"

## Section 3: Business Model and Google Contacts
- Describe your organization's work as it relates to YouTube: I am an independent creator. I make original animated stories from Indian mythology for families on my channel Kathaverse Studio TV (https://www.youtube.com/@Kathaversetvstudio): a 4-7 minute episode plus Shorts every day, each ending at the real temple or place linked to the story, with a simple moral lesson and sources in the description. I also run a travel and temple guide channel, Itscrazyworldtour. All art, scripts and edits are my own. My private tool uses the YouTube Data API only to upload my own approved videos to my own channels as private with a scheduled publish time, set episode thumbnails, and read my own channels' statistics. Every video is watched and approved by me before upload. The tool has no other users and collects no data about other people.
- Who is your target audience?: tick Individual Content Creators (YouTubers, influencers) and Internal Users
- How does your API Client monetize or generate revenue?: tick Free service (we do not charge users)
- Do you currently have a designated Google Partner Manager or YouTube Partner Manager?: No, I do not have a Google representative
- How did you first learn about the YouTube Data API?: Google Developer Documentation
- Content Owner ID(s): (leave empty)
- Google Ads Customer ID(s): (leave empty)

## Section 4: API Client Overview and Access Information
- API Client Name: Kathaverse Publisher
- Does this API Client name contain the word "YouTube"?: No, the name does not contain "YouTube"
- Primary Access URL: https://ravkasu.github.io/kathaverse/
- Privacy Policy URL: https://ravkasu.github.io/kathaverse/privacy.html
- Terms of Service URL: https://ravkasu.github.io/kathaverse/terms.html
- Is your API Client publicly accessible?: No

## Section 5: Use Cases and Quota Extension Details
- How many project numbers are you adding?: 1
- Google Cloud Project Number: 526642194104
- Use Case Category: tick Video Uploading & Account Management, Internal Company Tool, Analytics & Reporting
- Does this API Client require users to sign in with their Google Account (OAuth 2.0)?: Yes
- Expected API Usage Volume: About 19,300 units per day: about 12 videos.insert (19,200 units), 2 thumbnails.set (100 units) and about 20 channels.list / videos.list calls.
- Privacy Policy Screenshots: Safari screenshot of https://ravkasu.github.io/kathaverse/privacy.html (with address bar) → privacy-policy-page.png
- Homepage Screenshot: Safari screenshot of https://ravkasu.github.io/kathaverse/ (with address bar) → homepage.png
- Terms of Service Documentation: docs/quota-evidence/terms-of-service.pdf
- Conditional Evidence (d): docs/quota-evidence/upload-script.pdf
- Endpoints: tick youtube.videos.insert, youtube.videos.list, youtube.videos.update, youtube.thumbnails.set, youtube.channels.list, youtube.playlists.insert, youtube.playlists.list, youtube.playlistItems.insert, youtube.playlistItems.list
- What is the total quota you are requesting?: Above Default quota → 30000
- videos.insert quota: 20000

## Demo Account Credentials
- Username/Email: (leave empty)
- Password: (leave empty)
- Login URL: (leave empty)
- Special Instructions: Internal-only command-line tool used by the channel owner on his own computer. There is no login page and no demo account. A complete, working upload script is attached in Section 6 (upload-script.pdf), along with the architecture and user-flow diagrams.
- Acknowledgment: tick

## Section 6: Additional Evidence and Documentation Requirements
- Architecture Diagram: docs/quota-evidence/architecture-diagram.png
- User Flow Diagrams: docs/quota-evidence/user-flow-diagram.png
- Other Supporting Materials: docs/quota-evidence/upload-script.pdf

## Section 7: Attestations and Submission
- Tick all 7 boxes

## Privacy Policy URL (make once)
1. https://sites.google.com → Blank site
2. Title: Kathaverse Privacy Policy
3. Paste the text from docs/quota-evidence/privacy-policy.txt
4. Publish → web address: kathaverse-privacy → Publish
5. Copy the link (https://sites.google.com/view/kathaverse-privacy) into "Privacy Policy URL"

## Section 5: Quota Details (after ticking endpoints)
- Total Per Day Quota: 30000
- Detailed Justification: I publish my own original videos on a fixed daily schedule. Kathaverse Studio TV releases 1 animated episode and 3 Shorts every day at 2 pm IST, and my travel channel Itscrazyworldtour releases about 5 Shorts a day, so I need about 12 uploads per day. At 1,600 units per videos.insert that is about 19,200 units, plus thumbnails.set for episodes (about 100 units), playlist updates to group episodes (about 200 units) and a few channels.list / videos.list calls for my own daily report (about 20 units), for a total of about 19,500 units per day. The default 10,000 units allows only 6 uploads, so videos are held back every day. 30,000 units covers the daily schedule with room for occasional re-uploads and corrections. All uploads are my own videos, watched and approved by me first, uploaded as private with a scheduled publish time. No search.list is used, and no data about other users is accessed.
