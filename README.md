## University of Leeds School of Computer Science

#### COMP 3011 , 2024 - 2025

Web Services and Web Data

# A RESTful API for Rating Professors

```
By Samuil Georgiev | 201620859 | sc22sg@leeds.ac.uk
```
Date: 09/03/2025


### The Database

I designed the database using Django’s ORM to address the real-world scenario of rating
professors. The schema consists of the following tables:

Professor

- professor_id (CharField, max_length=10, unique)
    - A unique identifier (e.g., "BH1", "MJ1").
- name (CharField, max_length=255)
    - The full name of the professor.

Module
- module_code (CharField, max_length=10, unique)
    - A unique code for the module (e.g., "TT1", "S1").
- name (CharField, max_length=255)
    - The name of the module.

ModuleInstance: Represents a specific instance of a taught module.
- ForeignKey to Module: Each instance is associated with one module.
- year (IntegerField): The first year of the academic year (e.g., 20 24 for 20 24 - 25 ).
- semester (IntegerField): The semester of teaching.
- Many-to-Many with Professor: One or more professors can teach a module instance.

Rating: Stores ratings submitted by users for a professor in a specific module instance.
- ForeignKey to Django’s built-in User model: Represents the student who submitted
the rating.
- ForeignKey to Professor: The professor who the user is rating.
- ForeignKey to ModuleInstance: The specific module instance for which the rating
applies.
- rating (IntegerField): An integer between 1 and 5.
- created_at (DateTimeField, auto_now_add=True): Timestamp of rating submission.

In addition, Django’s built-in authentication system manages user accounts. I created a
superuser/admin for managing professors, modules, and module instances through the Django
admin site. Normal users register via the API. This structure ensures that module and
professor data remain under the control of the service administrator.

### The API

I implemented the RESTful API using Django and Django REST Framework (DRF). Each
endpoint adheres to REST constraints and offloads data processing to the server.

Endpoints Overview

- Register User
    - URL: /api/register/
    - Method: POST


```
    o Request Data:
       {"username": "Samuil", "email": "test@test.com", "password": "leeds"}
    o Response:
       ▪ On success:
          {"message": "User registered. Now try to log in."} (HTTP 201)
       ▪ On error: JSON error message with status code.
```
- Login
    - URL: /api/login/
    - Method: POST
```
    o Request Data:
       {"username": "sami", "password": "sami"}
    o Response:
       ▪ On success:
          {"message": "Login - Done."} (HTTP 200)
       ▪ On failure: Error message (HTTP 401).
```
- Logout
    - URL: /api/logout/
    - Method: POST
```
    o Response:
       ▪ On success:
          {"message": "Logout - Done."} (HTTP 200)
       ▪ On failure: Error message (HTTP 401).
```
- List Module Instances
    - URL: /api/list/
    - Method: GET
```
    o Response Data: A JSON array of module instances.
       Each object includes:
          ▪ module_code, name (module name), year, semester
          ▪ An array: associated professors (each containing professor_id and
             name).
```
- View Overall Professor Ratings
    - URL: /api/view/
    - Method: GET
```
    o Response Data: A JSON array.
       ▪ Each object includes professor_id, name, and averageRating
          (represented as a string of stars, e.g., "*****").
```
- View Average Rating for a Specific Professor in a Module
    - URL: /api/average/<professor_id>/<module_code>/
    - Method: GET
```
    o Response Data:
       ▪ A JSON object containing:
          professor_id, professor_name, module_code, module_name, and
          averageRating (e.g., "***").
    o Status Codes:
       ▪ On success: HTTP 200.
       ▪ On failure: HTTP 404.
```

- Rate a Professor
    - URL: /api/rate/
    - Method: POST
```
    o Request Data:
       {"professor_id": "JS1", "module_code": "P1", "year": 202 0 , "semester": 1 ,
       "rating": 2 }
    o Response:
       ▪ On success: Confirmation message with details (HTTP 201).
       ▪ On errors (e.g., missing fields, invalid data, not authenticated): JSON
          error message with the appropriate status code.
```

All endpoints include proper error handling and input validation. This ensures only
authenticated users can rate professors while allowing anyone to view the module instances
and ratings.

### The Client

I implemented the command‐line client in Python 3 using the requests and getpass libraries.
The client follows the specification exactly by supporting the commands: register, login,
logout, list, view, average, and rate.

Key features of the implementation

- CSRF Handling: Upon initialization, the client triggers a GET request to the base
URL to obtain the CSRF cookie. A helper method, get_csrf_headers(), retrieves the csrftoken
from cookies and sets it in the headers (along with a matching Referer header) for every
POST request. This ensures that the server receives proper CSRF headers.

- User Session Management: The client tracks login status using a boolean flag
logged_in. It prevents duplicate registration, or login attempts when already authenticated.

- Robust Error Handling: Wrapped in try/except blocks, API calls catch JSON decoding
errors and manage unexpected responses. The client performs input validations for numerical
fields. It also provides usage messages when the command syntax is incorrect.

- Output Formatting: For the list command, the client prints a formatted table with
headers. It includes the module code, module name, year, semester, and the associated
professors. Similarly, when viewing ratings or average ratings, the client displays output in a
clear and presentable way.

### Using the client

To run the client, first ensure that Python 3 and the requests library are installed. If not, install
requests using ```pip install requests```

Then, execute the client script from the command line ```python client.py```


The client will automatically connect to https://sc22sg.pythonanywhere.com/api. Once
running, the available commands are:

- ```register```: Prompts for username, email, and password, then registers a new user.
    (Note: Error message shows if the user is logged in.)
- ```login sc22sg.pythonanywhere.com```: Prompts for username and password, and sets
    the client as logged in upon successful authentication.
- ```logout```: Logs out the current user.
- ```list```: Retrieves and displays (formatted in a table) a list of all module instances along
    with the professors teaching them.
- ```view```: Displays the overall ratings of all professors in the system.
- ```average <professor_id> <module_code>```: Displays the average rating for the
    specified professor in the specified module.
- ```rate <professor_id> <module_code> <year> <semester> <rating>```: Submits a
    rating (integer between 1 and 5) for the specified professor in the specified module
    instance. (Note: Only logged in users are allowed to submit ratings.)
- ```exit```: Exits the application.

Additionally, clear error messages are shown if the server response is not valid JSON or if the
input has been formatted incorrectly.



