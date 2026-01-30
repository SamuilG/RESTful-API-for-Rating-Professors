import requests
import getpass

class Client:


    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')  # remove trailing slash if present.
        self.session = requests.Session()
        # obtain CSRF cookie.
        self.session.get(self.base_url)
        self.logged_in = False

    # get CSRF headers.
    def get_csrf_headers(self):
        csrf_token = self.session.cookies.get('csrftoken', '')
        return {
            'X-CSRFToken': csrf_token,
            'Referer': self.base_url
        }

    def register(self):
        if self.logged_in:
            print("Already logged in. Logout first.")
            return

        username = input("Enter username: ")
        email = input("Enter email: ")
        password = getpass.getpass("Enter password: ")

        data = {'username': username, 'email': email, 'password': password}
        # csrf headers for POST request.
        headers = self.get_csrf_headers()
        response = self.session.post(f"{self.base_url}/register/", json=data, headers=headers)
        try:
            result = response.json()
            # print(result)
            print(result.get("message") or result.get("error") or result)

        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)

    def login(self):

        if self.logged_in:
            print("Already logged in.")
            return

        username = input("Enter username: ")
        password = getpass.getpass("Enter password: ")

        data = {'username': username, 'password': password}
        # csrf
        headers = self.get_csrf_headers()
        response = self.session.post(f"{self.base_url}/login/", json=data, headers=headers)
        try:
            result = response.json()
            # print(result)
            # print(result.get("message") or result.get("error") or result)
            if result.get("success"):
                print(result["success"])
                self.logged_in = True
            else:
                print(result.get("message") or result.get("error") or result)

        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)

    def logout(self):
        # csrf
        headers = self.get_csrf_headers()
        response = self.session.post(f"{self.base_url}/logout/", headers=headers)
        try:
            result = response.json()
            # print(result)
            print(result.get("message") or result.get("error") or result)
            self.logged_in = False
        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)

    def list_module_instances(self):
        response = self.session.get(f"{self.base_url}/list/")
        try:
            data = response.json()
        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)
            return

        # for item in data:
        #     professors = ', '.join([f"{p['professor_id']} ({p['name']})" for p in item['professors']])
        #     print(f"{item['module_code']}: {item['moduleName']} | Year: {item['year']} | Semester: {item['semester']} | Professors: {professors}")

        # header row
        print(f"{'Module Code':<12} | {'Module Name':<20} | {'Year':<4} | {'Sem':<3} | Professors")
        print("-"*70)

        for item in data:
            professors = ', '.join([f"{p['professor_id']} ({p['name']})" for p in item['professors']])
            print(f"{item['module_code']:<12} | "
                f"{item['moduleName']:<20} | "
                f"{item['year']:<4} | "
                f"{item['semester']:<3} | "
                f"{professors}")

    def view_ratings(self):
        response = self.session.get(f"{self.base_url}/view/")
        try:
            data = response.json()
        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)
            return

        for prof in data:
            print(f"The rating of Professor {prof['name']} ({prof['professor_id']}) is {prof['averageRating']}")

    def average_rating(self, professor_id, module_code):
        response = self.session.get(f"{self.base_url}/average/{professor_id}/{module_code}/")
        try:
            data = response.json()
            # print(data)
            # print(data.get("message") or data.get("error") or data)
            if 'error' in data:
                print(f"Error: {data['error']}")
            else:
                print(f"The rating of Professor {data['professor_name']} ({data['professor_id']}) in module {data['module_name']} ({data['module_code']}) is {data['averageRating']}")
        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)

    def rate_professor(self, professor_id, module_code, year, semester, rating):

        if not self.logged_in:
            print("Please login first.")
            return

        data = {
            'professor_id': professor_id,
            'module_code': module_code,
            'year': year,
            'semester': semester,
            'rating': rating
        }

        # csrf
        headers = self.get_csrf_headers()
        response = self.session.post(f"{self.base_url}/rate/", json=data, headers=headers)
        try:
            result = response.json()
        except ValueError:
            print("Response is not valid JSON:")
            print(response.text)
            return

        if 'error' in result:
            print(f"Error: {result['error']}")
        else:
            print(f"Successfully rated Professor {result['professor_id']} "
                  f"in module {result['module_code']} for year {result['year']} "
                  f"semester {result['semester']} with rating {result['rating']}.")

    def run(self):
        print("***** Professor Rating Service *****")
        print("Use commands from the brief. Type 'exit' to exit.")
        while True:
            cmd = input(">>> ").strip().split()

            if not cmd:
                continue

            cmd[0] = cmd[0].lower().strip()
            if cmd[0] == 'register':
                self.register()
            elif cmd[0] == 'login':
                if len(cmd) != 2 or cmd[1] != 'sc22sg.pythonanywhere.com':
                    print("Usage: login sc22sg.pythonanywhere.com")
                else:
                    self.login()
            elif cmd[0] == 'logout':
                if len(cmd) != 1:
                    print("Usage: logout")
                else:
                    self.logout()
            elif cmd[0] == 'list':
                if len(cmd) != 1:
                    print("Usage: list")
                else:
                    self.list_module_instances()
            elif cmd[0] == 'view':
                if len(cmd) != 1:
                    print("Usage: view")
                else:
                    self.view_ratings()
            elif cmd[0] == 'average':
                if len(cmd) != 3:
                    print("Usage: average <professor_id> <module_code>")
                else:
                    self.average_rating(cmd[1], cmd[2])
            elif cmd[0] == 'rate':
                if len(cmd) != 6:
                    print("Usage: rate <professor_id> <module_code> <year> <semester> <rating>")
                else:
                    try:
                        self.rate_professor(cmd[1], cmd[2], int(cmd[3]), int(cmd[4]), int(cmd[5]))
                    except ValueError:
                        print("Year, semester and rating must be integers.")
            elif cmd[0] in ('exit'):
                print("Exiting.")
                break
            else:
                print("Unknown command. See cw brief for commands.")

if __name__ == "__main__":
    base_url = ("https://sc22sg.pythonanywhere.com/api").strip()
    # base_url = ("https://leeds2temp.pythonanywhere.com/api").strip()
    client = Client(base_url)
    client.run()
