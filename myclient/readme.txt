I. CLIENT USAGE

Below is a quick reference for using the Python-based command-line client to interact with the  Professor Rating Service.

1) Launch the Client
   - Navigate to the "myclient" directory in your terminal.
   - Run: python client.py

2) Commands Overview

   register
      - Registers a new user with username, email, and password.
      - Usage: type "register" and follow prompts.

   login sc22sg.pythonanywhere.com
      - Logs in to the service.
      - Usage: login sc22sg.pythonanywhere.com
      - Prompts for your username and password.

   logout
      - Logs out of the service if currently logged in.

   list
      - Lists all module instances.

   view
      - Views the overall ratings of all professors.

   average <professor_id> <module_code>
      - Shows the average rating of a specific professor in a specific module.

   rate <professor_id> <module_code> <year> <semester> <rating>
      - Rates a professor (1–5) in a particular module instance. Must be logged in first.

   exit
      - Exits the application.

3) Installation Notes
   - Requires Python 3.x and the "requests" library. Install with:
       pip install requests

II. PYTHONANYWHERE DOMAIN

   https://sc22sg.pythonanywhere.com

   All service APIs are hosted under:
   https://sc22sg.pythonanywhere.com/api

III. ADMIN ACCOUNT CREDENTIALS

   - Admin site URL: hush hush secret
   - Admin username: hush hush secret
   - Admin password: hush hush secret

IV. ADDITIONAL INFORMATION

 - Make sure you have  a stable internet connection while using the client so that HTTP requests can reach the service.


