from .imports import *
from .back import User, Reader, Librairian, Book, BookCopy, Borrowing

class GUI:
    def __init__(self, app):
        self.app = app
        self.root = tk.Tk()
        bg_color = self.app.settings.get('gui', {}).get('bg_color', 'white')
        self.root.configure(bg=bg_color)
        self.container = tk.Frame(self.root, bg=bg_color)
        self.container.pack(fill=tk.BOTH, expand=True)
        self.apply_settings()
        self.current_window = None
        self.session_user = None
        self.selected_object = None
        # Initialize window instances
        self.home = Home(self, 'home')
        self.connect = Connect(self, 'connect')
        self.signup = SignUp(self, 'signup')
        self.browse = Browse(self, 'browse')
        self.borrowing = Borrow(self, 'borrowing')
        self.details = Details(self, 'details')
        self.credits = Credits(self, 'credits')

        self.windows = {
            'home': self.home,
            'connect': self.connect,
            'signup': self.signup,
            'browse': self.browse,
            'borrowing': self.borrowing,
            'details': self.details,
            'credits': self.credits
        }

        self.loadWindow('home')
        self.root.mainloop()

    def apply_settings(self):
        # Apply settings to the root window
        gui_settings = self.app.settings.get('gui', {})
        app_settings = self.app.settings.get('app', {})
        if 'window_size' in gui_settings:
            self.root.geometry(gui_settings['window_size'])
        if 'font_family' in gui_settings:
            self.font = gui_settings['font_family']
        if 'title' in app_settings:
            self.root.title(app_settings['title'])
            self.appName = app_settings['title']
        if 'bg_color' in gui_settings:
            self.root.configure(bg=gui_settings['bg_color'])
        else:
            self.root.configure(bg='white')
        # Additional settings can be applied here
       
        
        
    def loadWindow(self, name):
        if self.current_window:
            self.current_window.hide()
        self.current_window = self.windows.get(name)
        if self.current_window:
            if name == 'details':
                self.details.reload()
            elif name == 'borrowing':
                self.borrowing.reload()
            self.current_window.show()

    def login(self, user):
        self.session_user = user
        self.home.Con_reload()  # Reload home to show logged-in state
        self.browse.reload()  # Reload browse to show user-specific buttons
        self.borrowing.reload()  # Reload borrowing to show user-specific borrowings
        self.details.reload()
        self.loadWindow('home')

    def logout(self):
        self.session_user = None
        self.home.Con_reload()  # Reload home to show logged-out state
        self.loadWindow('home')
        
        

""" Window Classes """

class Window:
    def __init__(self, gui:GUI, window_name) :
        self.gui = gui
        self.windowName = window_name
        bg_color = self.gui.app.settings.get('gui', {}).get('bg_color', 'white')
        self.frame = tk.Frame(self.gui.container, bg=bg_color)
        self.widgets = []
        self.packed = False

    def pack(self):
        if self.windowName not in ["home","connect","signup"] and self.gui.session_user != None:
            self.windowBanner()
        for w in self.widgets:
            w.pack(pady=8)
        print(f"packing window : {self.windowName} " + (f"- User : {self.gui.session_user.Nom}" if self.gui.session_user else "No user"))

    def show(self):
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.gui.root.update_idletasks()
        if not self.packed:
            self.pack()
            self.packed = True

    def hide(self):
        self.frame.pack_forget()

    def goTo(self, name):
        self.gui.loadWindow(name)

    def windowBanner(self):
        if hasattr(self, 'bannerFrame'):
            self.bannerFrame.destroy()
        self.bannerFrame = tk.Frame(self.frame)
        self.bannerFrame.pack(side=tk.TOP, fill=tk.X)
        def go_to_user_details():
            self.gui.selected_object = self.gui.session_user
            self.goTo("details")
        for name in self.gui.windows.keys():
            if name != self.windowName and name not in ["connect", "signup"]:
                if name == "details":
                    btn = tk.Button(self.bannerFrame, text=name.capitalize(), command=go_to_user_details)
                else:
                    btn = tk.Button(self.bannerFrame, text=name.capitalize(), command=lambda n=name: self.goTo(n))
                btn.pack(side=tk.LEFT, padx=5, pady=5)
        # Add logout button if user is logged in
        if self.gui.session_user:
            logout_btn = tk.Button(self.bannerFrame, text="Logout", command=self.gui.logout)
            logout_btn.pack(side=tk.RIGHT, padx=5, pady=5)
        

class Home(Window):
    def __init__(self, gui, window_name="Home"):
        super().__init__(gui, window_name)
        self.widgets.append(tk.Label(self.frame, text=self.gui.appName, font=(self.gui.font, 40)))
        if self.gui.session_user == None :
            self.connectBoard()
        else :
            self.browsingBoard()
        
    def connectBoard(self):
        self.widgets.append(tk.Button(self.frame, text="Connect", command=lambda: self.goTo("connect")))
        self.widgets.append(tk.Button(self.frame, text="Sign Up", command=lambda: self.goTo("signup")))


    def browsingBoard(self):
        self.widgets.append(tk.Label(self.frame, text=f"Welcome to the {self.gui.session_user.Role} Board\n-\n{self.gui.session_user.Nom} {self.gui.session_user.Prenom}", font=(self.gui.font, 20)))
        self.widgets.append(tk.Button(self.frame, text="Browse", command=lambda: self.goTo("browse")))
        self.widgets.append(tk.Button(self.frame, text="Borrowing", command=lambda: self.goTo("borrowing")))
        self.widgets.append(tk.Button(self.frame, text="Details", command=self.go_to_user_details))
        self.widgets.append(tk.Button(self.frame, text="Credits", command=lambda: self.goTo("credits")))

    def go_to_user_details(self):
        self.gui.selected_object = self.gui.session_user
        self.goTo("details")

    
    def Con_reload(self):
        # Destroy current widgets
        for widget in self.widgets:
            widget.destroy()
        self.widgets = []
        self.packed = False
        # Re-setup based on session user
        self.widgets.append(tk.Label(self.frame, text=self.gui.appName, font=(self.gui.font, 40)))
        if self.gui.session_user is not None:
            self.browsingBoard()
        else:
            self.connectBoard()

class Connect(Window):
    def __init__(self, gui, window_name="Connect"):
        super().__init__(gui, window_name)
        self.widgets.append(tk.Label(self.frame, text="Login", font=(self.gui.font, 20)))
        self.email_label = tk.Label(self.frame, text="Email:")
        self.email_entry = tk.Entry(self.frame)
        self.password_label = tk.Label(self.frame, text="Password:")
        self.password_entry = tk.Entry(self.frame, show="*")
        self.login_button = tk.Button(self.frame, text="Login", command=self.attempt_login)
        self.signup_button = tk.Button(self.frame, text="Go to Sign Up", command=lambda: self.goTo("signup"))
        self.error_label = tk.Label(self.frame, text="", fg="red")
        self.widgets.extend([
            self.email_label, self.email_entry,
            self.password_label, self.password_entry,
            self.login_button, self.signup_button, self.error_label
        ])

    def attempt_login(self):
        email = self.email_entry.get()
        password = self.password_entry.get()
        users = self.gui.app.back.get_users(email=email)
        if users and users[0].checkPassword(password):
            self.gui.login(users[0])
        else:
            self.error_label.config(text="Invalid email or password")

class SignUp(Window):
    def __init__(self, gui, window_name="SignUp"):
        super().__init__(gui, window_name)
        self.widgets.append(tk.Label(self.frame, text="Sign Up", font=(self.gui.font, 20)))
        self.nom_label = tk.Label(self.frame, text="Last Name:")
        self.nom_entry = tk.Entry(self.frame)
        self.prenom_label = tk.Label(self.frame, text="First Name:")
        self.prenom_entry = tk.Entry(self.frame)
        self.email_label = tk.Label(self.frame, text="Email:")
        self.email_entry = tk.Entry(self.frame)
        self.password_label = tk.Label(self.frame, text="Password:")
        self.password_entry = tk.Entry(self.frame, show="*")
        self.role_label = tk.Label(self.frame, text="Role:")
        self.role_var = tk.StringVar(value="Reader")
        self.role_menu = tk.OptionMenu(self.frame, self.role_var, "Reader", "Librairian")
        self.signup_button = tk.Button(self.frame, text="Sign Up", command=self.attempt_signup)
        self.login_button = tk.Button(self.frame, text="Go to Login", command=lambda: self.goTo("connect"))
        self.error_label = tk.Label(self.frame, text="", fg="red")
        self.widgets.extend([
            self.nom_label, self.nom_entry,
            self.prenom_label, self.prenom_entry,
            self.email_label, self.email_entry,
            self.password_label, self.password_entry,
            self.role_label, self.role_menu,
            self.signup_button, self.login_button, self.error_label
        ])

    def attempt_signup(self):
        nom = self.nom_entry.get()
        prenom = self.prenom_entry.get()
        email = self.email_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get()
        if not all([nom, prenom, email, password]):
            self.error_label.config(text="All fields are required")
            return
        # Check if email already exists
        existing_users = self.gui.app.back.get_users(email=email)
        if existing_users:
            self.error_label.config(text="Email already registered")
            return
        # Create user
        if role == "Reader":
            user = Reader(nom, prenom, email, Mdp=password)
        else:
            user = Librairian(nom, prenom, email, Mdp=password)
        self.gui.app.back.add_user(user)
        self.error_label.config(text="Sign up successful! Please login.", fg="green")

class Browse(Window):
    def __init__(self, gui, window_name="Browse"):
        super().__init__(gui, window_name)
        self.widgets.append(tk.Label(self.frame, text="Browse Library", font=(self.gui.font, 20)))
        # Dropdown for selection
        self.category_var = tk.StringVar(value="Books")
        if self.gui.session_user and self.gui.session_user.Role == "Reader":
            self.category_menu = tk.OptionMenu(self.frame, self.category_var, "Books", command=self.on_category_change)
        else:
            self.category_menu = tk.OptionMenu(self.frame, self.category_var, "Books", "Copies", "Borrows", "Users", command=self.on_category_change)
        self.widgets.append(self.category_menu)
        # Filter input
        self.available_filters = {
            "Books": "auteur, category, title, editor",
            "Copies": "auteur, title, status",
            "Borrows": "borrower, date, book_title",
            "Users": "name, role"
        }
        self.filter_examples = {
            "Books": "Auteur=Georges Orwell; Category=Documentaire",
            "Copies": "Auteur=Orwell; Status=False",
            "Borrows": "Borrower=John; Date=2023; Book_title=1984",
            "Users": "Name=Doe; Role=Reader"
        }
        self.filter_label = tk.Label(self.frame, text=f"Available filters: {self.available_filters['Books']}\n(e.g., {self.filter_examples['Books']}):")
        self.filter_entry = tk.Entry(self.frame)
        self.apply_filter_button = tk.Button(self.frame, text="Apply Filters", command=self.apply_filters)
        self.widgets.extend([self.filter_label, self.filter_entry, self.apply_filter_button])
        self.filters = {}
        self.filter_keys = {
            "Books": {"auteur": "Auteur", "category": "categorie", "title": "titre", "editor": "Editeur"},
            "Copies": {"auteur": "Auteur", "title": "titre", "status": "isBorrowed"},
            "Borrows": {"borrower": "borrower_name", "date": "dateDebPret", "book_title": "book_title"},
            "Users": {"name": "Nom", "role": "Role"}
        }
        # Sort options
        self.sort_options = {
            "Books": ["None", "Title", "Author", "Editor", "Category"],
            "Copies": ["None", "Title", "Author", "Status"],
            "Borrows": ["None", "Borrower", "Date", "Book"],
            "Users": ["None", "Name"]
        }
        self.sort_var = tk.StringVar(value="None")
        self.sort_menu = tk.OptionMenu(self.frame, self.sort_var, *self.sort_options["Books"], command=self.on_sort_change)
        self.widgets.append(self.sort_menu)
        # Create scrollable frame
        self.canvas = tk.Canvas(self.frame)
        self.scrollbar = tk.Scrollbar(self.frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.items_frame = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.items_frame, anchor="nw")
        self.items_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.widgets.append(self.canvas)
        self.widgets.append(self.scrollbar)
        # Populate with items as buttons
        self.item_buttons = []
        self.refresh_items()
        # If librarian, add buttons based on category
        if self.gui.session_user and self.gui.session_user.Role == "Librairian":
            self.add_button = tk.Button(self.frame, text="Add Book", command=self.add_book)
            self.widgets.append(self.add_button)
            self.add_button.pack_forget()  # Hide initially
        print("Browser initiated with" + (f"User {self.gui.session_user.Nom}" if self.gui.session_user else "No User"))

    def on_category_change(self, value):
        self.refresh_items()
        # Update filter label example
        self.filter_label.config(text=f"Available filters: {self.available_filters[value]}\n(e.g., {self.filter_examples[value]}):")
        # Update sort menu options
        self.sort_var.set("None")
        self.sort_menu['menu'].delete(0, 'end')
        for option in self.sort_options[value]:
            self.sort_menu['menu'].add_command(label=option, command=tk._setit(self.sort_var, option, self.on_sort_change))
        if self.gui.session_user and self.gui.session_user.Role == "Librairian":
            if value == "Books":
                self.add_button.pack(side=tk.BOTTOM, pady=10)
            else:
                self.add_button.pack_forget()

    def on_sort_change(self, value):
        self.refresh_items()

    def apply_filters(self):
        self.filters = {}
        filter_text = self.filter_entry.get().strip()
        if not filter_text:
            self.refresh_items()
            return
        category = self.category_var.get()
        key_map = self.filter_keys.get(category, {})
        for part in filter_text.split(';'):
            part = part.strip()
            if '=' in part:
                key, value = part.split('=', 1)
                key = key.strip().lower()
                value = value.strip().lower()
                attr = key_map.get(key)
                if attr:
                    self.filters[attr] = value
        self.refresh_items()

    def go_to_details(self, item):
        self.gui.selected_object = item
        self.goTo('details')

    def borrow_selected(self):
        # For simplicity, since no selection now, maybe remove or change
        messagebox.showinfo("Info", "Select a book by clicking on it to borrow.")

    def add_book(self):
        # Simple add book dialog
        add_window = tk.Toplevel(self.gui.root)
        add_window.title("Add Book")
        tk.Label(add_window, text="Title:").grid(row=0, column=0)
        title_entry = tk.Entry(add_window)
        title_entry.grid(row=0, column=1)
        tk.Label(add_window, text="Author:").grid(row=1, column=0)
        author_entry = tk.Entry(add_window)
        author_entry.grid(row=1, column=1)
        tk.Label(add_window, text="Publisher:").grid(row=2, column=0)
        publisher_entry = tk.Entry(add_window)
        publisher_entry.grid(row=2, column=1)
        tk.Label(add_window, text="Category:").grid(row=3, column=0)
        category_entry = tk.Entry(add_window)
        category_entry.grid(row=3, column=1)
        tk.Label(add_window, text="Description:").grid(row=4, column=0)
        description_entry = tk.Entry(add_window)
        description_entry.grid(row=4, column=1)
        tk.Label(add_window, text="Copies:").grid(row=5, column=0)
        copies_entry = tk.Entry(add_window)
        copies_entry.grid(row=5, column=1)
        def save_book():
            titre = title_entry.get()
            auteur = author_entry.get()
            editeur = publisher_entry.get()
            categorie = category_entry.get()
            description = description_entry.get()
            nb_exemplaires = int(copies_entry.get()) if copies_entry.get().isdigit() else 0
            book = Book(titre=titre, Auteur=auteur, Editeur=editeur, categorie=categorie, description=description, nb_exemplaires=nb_exemplaires)
            print(f"Book : (#{book.id}){book.titre} by {book.Auteur}")
            self.gui.app.back.add_book(book)
            print(f"Book added with {nb_exemplaires} copies created automatically")
            messagebox.showinfo("Success", "Book added")
            add_window.destroy()
            self.refresh_items()
        tk.Button(add_window, text="Save", command=save_book).grid(row=6, column=0, columnspan=2)

    def get_available_copies(self, book_id):
        copies = self.gui.app.back.get_copies(book_id=book_id, isBorrowed=False)
        return len(copies)

    def borrow_book(self, book:Book):
        borrow_window = tk.Toplevel(self.gui.root)
        borrow_window.title("Borrow Book")
        tk.Label(borrow_window, text=f"{book.titre}", font=(self.gui.font, 20)).pack(pady=10)
        tk.Label(borrow_window, text=f"Auteur: {book.Auteur}\n Editeur:{book.Editeur}", font=(self.gui.font, 15)).pack(pady=10)
        description_message = tk.Message(borrow_window, text=book.description, font=(self.gui.font, 10), fg='black', bg='white', width=400, justify='left')
        description_message.pack(pady=10)
        tk.Label(borrow_window, text=f"If you borrow {book.titre}, you will be held liable for any return problems.\n Do you accept?").pack(pady=10)
        def confirm_borrow():
            copies = self.gui.app.back.get_copies(book_id=book.id, isBorrowed=False)
            if copies:
                copy = copies[0]
                try:
                    librairians = self.gui.app.back.get_users(Role="Librairian")
                    print(librairians)
                    self.gui.app.back.borrow_book(copy.copyId, self.gui.session_user.Id, librairians[randint(0,len(librairians)-1)].Id)
                    messagebox.showinfo("Success", f"Borrowed {book.titre}")
                    borrow_window.destroy()
                    self.refresh_items()
                    self.gui.borrowing.reload()
                except ValueError as e:
                    messagebox.showerror("Error", str(e))
            else:
                messagebox.showerror("Error", "No available copies")
        tk.Button(borrow_window, text="Yes", command=confirm_borrow).pack(side=tk.LEFT, padx=10)
        tk.Button(borrow_window, text="No", command=borrow_window.destroy).pack(side=tk.RIGHT, padx=10)

    def refresh_items(self):
        # Destroy existing buttons
        for btn in self.item_buttons:
            btn.destroy()
        self.item_buttons = []
        category = self.category_var.get()
        sort = self.sort_var.get()
        if category == "Books":
            items = self.gui.app.back.get_books()
            # For readers, filter to books with available copies
            if self.gui.session_user and self.gui.session_user.Role == "Reader":
                items = [item for item in items if self.get_available_copies(item.id) > 0]
            # Apply filters
            if self.filters:
                items = [item for item in items if all(
                    (isinstance(value, bool) and getattr(item, attr, None) == value) or
                    (not isinstance(value, bool) and str(getattr(item, attr, '')).lower().startswith(value))
                    for attr, value in self.filters.items()
                )]
            if sort == "Title":
                items.sort(key=lambda x: x.titre.lower())
            elif sort == "Author":
                items.sort(key=lambda x: x.Auteur.lower())
            elif sort == "Editor":
                items.sort(key=lambda x: x.Editeur.lower())
            elif sort == "Category":
                items.sort(key=lambda x: x.categorie.lower())
            for item in items:
                if self.gui.session_user and self.gui.session_user.Role == "Reader":
                    available = self.get_available_copies(item.id)
                    display_text = f"{item.titre} by {item.Auteur} ({available} available copies)"
                else:
                    total = item.nb_exemplaires
                    available = self.get_available_copies(item.id)
                    borrowed = total - available
                    display_text = f"{item.titre} by {item.Auteur} ({available} available, {borrowed} borrowed, {total} total)"
                if self.gui.session_user and self.gui.session_user.Role == "Reader":
                    btn = tk.Button(self.items_frame, text=display_text, command=lambda b=item: self.borrow_book(b), anchor='w', relief='flat', bg='white', fg='blue', font=(self.gui.font, 10), width=75)
                else:
                    btn = tk.Button(self.items_frame, text=display_text, command=lambda b=item: self.go_to_details(b), anchor='w', relief='flat', bg='white', fg='blue', font=(self.gui.font, 10), width=75)
                btn.pack(fill=tk.X, pady=2)
                self.item_buttons.append(btn)
        elif category == "Copies":
            items = self.gui.app.back.get_copies()
            # Apply filters
            if self.filters:
                items = [item for item in items if all(
                    (isinstance(value, bool) and getattr(item, attr, None) == value) or
                    (not isinstance(value, bool) and str(getattr(item, attr, '')).lower().startswith(value))
                    for attr, value in self.filters.items()
                )]
            if sort == "Title":
                items.sort(key=lambda x: x.titre.lower())
            elif sort == "Author":
                items.sort(key=lambda x: x.Auteur.lower())
            elif sort == "Status":
                items.sort(key=lambda x: x.isBorrowed)
            for item in items:
                display_text = f"Copy {item.copyId} of {item.titre} by {item.Auteur} - {'Borrowed' if item.isBorrowed else 'Available'}"
                btn = tk.Button(self.items_frame, text=display_text, command=lambda b=item: self.go_to_details(b), anchor='w', relief='flat', bg='white', fg='blue', font=(self.gui.font, 10), width=75)
                btn.pack(fill=tk.X, pady=2)
                self.item_buttons.append(btn)
        elif category == "Borrows":
            items = self.gui.app.back.get_borrows()
            # Enrich items with borrower_name and book_title for filtering and display
            for item in items:
                borrower = self.gui.app.back.get_users(Id=item.BorrowerId)[0]
                item.borrower_name = f"{borrower.Nom} {borrower.Prenom}"
                copy = self.gui.app.back.get_copies(copyId=item.copyId)[0]
                item.book_title = copy.titre
            # Apply filters
            if self.filters:
                items = [item for item in items if all(
                    (isinstance(value, bool) and getattr(item, attr, None) == value) or
                    (not isinstance(value, bool) and str(getattr(item, attr, '')).lower().startswith(value))
                    for attr, value in self.filters.items()
                )]
            if sort == "Borrower":
                items.sort(key=lambda x: x.borrower_name.lower())
            elif sort == "Date":
                items.sort(key=lambda x: x.dateDebPret)
            elif sort == "Book":
                items.sort(key=lambda x: x.book_title.lower())
            for item in items:
                display_text = f"Borrow {item.BorrowId} - {item.book_title} by {item.borrower_name} on {item.dateDebPret}"
                if item.dateFinPret is not None:
                    display_text += " (returned)"
                    fg_color = 'gray'
                else:
                    # Check if late (more than 14 days)
                    borrow_date = datetime.datetime.strptime(item.dateDebPret, '%Y-%m-%d')
                    days_since = (datetime.datetime.now() - borrow_date).days
                    if days_since > 14:
                        display_text += " (late)"
                        fg_color = 'red'
                    else:
                        fg_color = 'blue'
                btn = tk.Button(self.items_frame, text=display_text, command=lambda b=item: self.go_to_details(b), anchor='w', relief='flat', bg='white', fg=fg_color, font=(self.gui.font, 10), width=75)
                btn.pack(fill=tk.X, pady=2)
                self.item_buttons.append(btn)
        elif category == "Users":
            items = self.gui.app.back.get_users()
            # Apply filters
            if self.filters:
                items = [item for item in items if all(
                    (isinstance(value, bool) and getattr(item, attr, None) == value) or
                    (not isinstance(value, bool) and str(getattr(item, attr, '')).lower().startswith(value))
                    for attr, value in self.filters.items()
                )]
            if sort == "Name":
                items.sort(key=lambda x: x.Nom.lower() + " " + x.Prenom.lower())
            for item in items:
                display_text = f"{item.Nom} {item.Prenom} - {item.Role}"
                btn = tk.Button(self.items_frame, text=display_text, command=lambda b=item: self.go_to_details(b), anchor='w', relief='flat', bg='white', fg='blue', font=(self.gui.font, 10), width=75)
                btn.pack(fill=tk.X, pady=2)
                self.item_buttons.append(btn)

    def reload(self):
        # Save current state
        current_category = self.category_var.get() if hasattr(self, 'category_var') else "Books"
        current_filter = self.filter_entry.get() if hasattr(self, 'filter_entry') else ""
        current_sort = self.sort_var.get() if hasattr(self, 'sort_var') else "None"
        # Destroy all current widgets
        for widget in self.widgets:
            widget.destroy()
        self.widgets = []
        self.packed = False
        # Re-add label
        self.widgets.append(tk.Label(self.frame, text="Browse Library", font=(self.gui.font, 20)))
        # Re-add dropdown
        self.category_var = tk.StringVar(value=current_category)
        if self.gui.session_user and self.gui.session_user.Role == "Reader":
            self.category_menu = tk.OptionMenu(self.frame, self.category_var, "Books", command=self.on_category_change)
        else:
            self.category_menu = tk.OptionMenu(self.frame, self.category_var, "Books", "Copies", "Borrows", "Users", command=self.on_category_change)
        self.widgets.append(self.category_menu)
        # Re-add filter input
        self.filter_label = tk.Label(self.frame, text=f"Available filters: {self.available_filters[current_category]}\n(e.g., {self.filter_examples[current_category]}):")
        self.filter_entry = tk.Entry(self.frame)
        self.filter_entry.insert(0, current_filter)
        self.apply_filter_button = tk.Button(self.frame, text="Apply Filters", command=self.apply_filters)
        self.widgets.extend([self.filter_label, self.filter_entry, self.apply_filter_button])
        self.filters = {}
        # Re-add sort options
        self.sort_var = tk.StringVar(value=current_sort)
        self.sort_menu = tk.OptionMenu(self.frame, self.sort_var, *self.sort_options[current_category], command=self.on_sort_change)
        self.widgets.append(self.sort_menu)
        # Create scrollable frame
        self.canvas = tk.Canvas(self.frame)
        self.scrollbar = tk.Scrollbar(self.frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.items_frame = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.items_frame, anchor="nw")
        self.items_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.widgets.append(self.canvas)
        self.widgets.append(self.scrollbar)
        self.item_buttons = []
        self.refresh_items()
        # Add user-specific buttons
        if self.gui.session_user and self.gui.session_user.Role == "Librairian":
            self.add_button = tk.Button(self.frame, text="Add Book", command=self.add_book)
            self.widgets.append(self.add_button)
            self.add_button.pack_forget()  # Hide initially

class Borrow(Window):
    def __init__(self, gui, window_name):
        super().__init__(gui, window_name)
        self.current_frame = tk.Frame(self.frame)
        self.past_frame = tk.Frame(self.frame)
        self.widgets.extend([
            tk.Label(self.frame, text="My Borrowings", font=(self.gui.font, 20)),
            tk.Label(self.frame, text="Current Borrows:", font=(self.gui.font, 16)),
            self.current_frame,
            tk.Label(self.frame, text="Past Borrows:", font=(self.gui.font, 16)),
            self.past_frame
        ])
        self.reload()

    def current_borrows(self):
        # Clear current frame
        for widget in self.current_frame.winfo_children():
            widget.destroy()
        if not self.gui.session_user:
            tk.Label(self.current_frame, text="No user logged in").pack()
            return
        if self.gui.session_user.Role == "Librairian":
            borrows = self.gui.app.back.get_borrows(LibrairianId=self.gui.session_user.Id)
        else:
            borrows = self.gui.app.back.get_borrows(BorrowerId=self.gui.session_user.Id)
        current = [b for b in borrows if b.dateFinPret is None]
        if not current:
            tk.Label(self.current_frame, text="No current borrows").pack()
        else:
            for borrow in current:
                copy = self.gui.app.back.get_copies(copyId=borrow.copyId)[0]
                borrower = self.gui.app.back.get_users(Id=borrow.BorrowerId)[0]
                if self.gui.session_user.Role == "Librairian":
                    text = f"Copy {borrow.copyId}: {copy.titre} by {copy.Auteur} - Borrower: {borrower.Nom} {borrower.Prenom} - Borrowed on {borrow.dateDebPret}"
                else:
                    text = f"Copy {borrow.copyId}: {copy.titre} by {copy.Auteur} - Borrowed on {borrow.dateDebPret}"
                borrow_date = datetime.datetime.strptime(borrow.dateDebPret, '%Y-%m-%d')
                days_since = (datetime.datetime.now() - borrow_date).days
                if days_since > 14:
                    text += " (late)"
                    fg_color = 'white'
                    bg_color = 'red'
                else:
                    fg_color = 'black'
                    bg_color = 'lightblue'
                btn = tk.Button(self.current_frame, text=text, command=lambda b=borrow: self.go_to_borrow_details(b), anchor='w', relief='flat', bg=bg_color, fg=fg_color, font=(self.gui.font, 10), width=80)
                btn.pack(fill=tk.X, pady=2)

    def past_borrows(self):
        # Clear past frame
        for widget in self.past_frame.winfo_children():
            widget.destroy()
        if not self.gui.session_user:
            tk.Label(self.past_frame, text="No user logged in").pack()
            return
        if self.gui.session_user.Role == "Librairian":
            borrows = self.gui.app.back.get_borrows()
        else:
            borrows = self.gui.app.back.get_borrows(BorrowerId=self.gui.session_user.Id)
        past = [b for b in borrows if b.dateFinPret is not None]
        if not past:
            tk.Label(self.past_frame, text="No past borrows").pack()
        else:
            for borrow in past:
                copy = self.gui.app.back.get_copies(copyId=borrow.copyId)[0]
                borrower = self.gui.app.back.get_users(Id=borrow.BorrowerId)[0]
                if self.gui.session_user.Role == "Librairian":
                    text = f"Copy {borrow.copyId}: {copy.titre} by {copy.Auteur} - Borrower: {borrower.Nom} {borrower.Prenom} - Borrowed {borrow.dateDebPret} to {borrow.dateFinPret}"
                else:
                    text = f"Copy {borrow.copyId}: {copy.titre} by {copy.Auteur} - Borrowed {borrow.dateDebPret} to {borrow.dateFinPret}"
                btn = tk.Button(self.past_frame, text=text, command=lambda b=borrow: self.go_to_borrow_details(b), anchor='w', relief='flat', bg='lightgreen', fg='black', font=(self.gui.font, 10), width=80)
                btn.pack(fill=tk.X, pady=2)

    def go_to_borrow_details(self, borrow):
        self.gui.selected_object = borrow
        self.goTo('details')


    def reload(self):
        # Destroy all current widgets
        for widget in self.widgets:
            widget.destroy()
        self.widgets = []
        self.packed = False
        # Re-add label
        self.widgets.append(tk.Label(self.frame, text="My Borrowings", font=(self.gui.font, 20)))
        # Re-create frames
        self.current_frame = tk.Frame(self.frame)
        self.past_frame = tk.Frame(self.frame)
        self.widgets.extend([
            tk.Label(self.frame, text="Current Borrows:", font=(self.gui.font, 16)),
            self.current_frame,
            tk.Label(self.frame, text="Past Borrows:", font=(self.gui.font, 16)),
            self.past_frame
        ])
        self.current_borrows()
        self.past_borrows()

class Details(Window):
    def __init__(self, gui, window_name):
        super().__init__(gui, window_name)
        if self.gui.selected_object == None :
            self.gui.selected_object = self.gui.session_user
        if isinstance(self.gui.selected_object, User):
            self.UserDetails()
        if isinstance(self.gui.selected_object, Book):
            self.BookDetails()
        if isinstance(self.gui.selected_object, BookCopy):
            self.BookCopyDetails()
        if isinstance(self.gui.selected_object, Borrowing):
            self.BorrowingDetails()


    def UserDetails(self):
        # Display and edit user details
        obj = self.gui.selected_object
        self.widgets.append(tk.Label(self.frame, text=f"Details for {obj.Nom} {obj.Prenom}", font=(self.gui.font, 16)))
        # Nom
        self.widgets.append(tk.Label(self.frame, text="Nom:"))
        self.nom_entry = tk.Entry(self.frame)
        self.nom_entry.insert(0, obj.Nom)
        self.widgets.append(self.nom_entry)
        # Prenom
        self.widgets.append(tk.Label(self.frame, text="Prenom:"))
        self.prenom_entry = tk.Entry(self.frame)
        self.prenom_entry.insert(0, obj.Prenom)
        self.widgets.append(self.prenom_entry)
        # Email
        self.widgets.append(tk.Label(self.frame, text="Email:"))
        self.email_entry = tk.Entry(self.frame)
        self.email_entry.insert(0, obj.email or "")
        self.widgets.append(self.email_entry)
        # Role (editable for librarian)
        self.widgets.append(tk.Label(self.frame, text="Role:"))
        if self.gui.session_user and self.gui.session_user.Role == "Librairian":
            self.role_var = tk.StringVar(value=obj.Role)
            self.role_menu = tk.OptionMenu(self.frame, self.role_var, "Reader", "Librairian")
            self.widgets.append(self.role_menu)
        else:
            self.role_label = tk.Label(self.frame, text=obj.Role)
            self.widgets.append(self.role_label)
        # Password (only if editing own or librarian)
        if self.gui.session_user and (self.gui.session_user.Id == obj.Id or self.gui.session_user.Role == "Librairian"):
            self.widgets.append(tk.Label(self.frame, text="New Password (leave blank to keep):"))
            self.mdp_entry = tk.Entry(self.frame, show="*")
            self.widgets.append(self.mdp_entry)
        # Save button
        self.save_user_btn = tk.Button(self.frame, text="Save Changes", command=self.save_user)
        self.widgets.append(self.save_user_btn)
        # Delete account button (only for own account, if no current borrows)
        if self.gui.session_user and obj.Id == self.gui.session_user.Id:
            borrows = self.gui.app.back.get_borrows(BorrowerId=obj.Id)
            current = [b for b in borrows if b.dateFinPret is None]
            if not current:
                self.delete_btn = tk.Button(self.frame, text="Delete Account", command=self.delete_account)
                self.widgets.append(self.delete_btn)

    def save_user(self):
        obj = self.gui.selected_object
        nom = self.nom_entry.get()
        prenom = self.prenom_entry.get()
        email = self.email_entry.get()
        updates = {}
        if nom != obj.Nom:
            updates['Nom'] = nom
        if prenom != obj.Prenom:
            updates['Prenom'] = prenom
        if email != (obj.email or ""):
            updates['email'] = email
        if hasattr(self, 'role_var') and self.role_var.get() != obj.Role:
            updates['Role'] = self.role_var.get()
        if hasattr(self, 'mdp_entry') and self.mdp_entry.get():
            updates['Mdp'] = self.mdp_entry.get()
        if updates:
            self.gui.app.back.edit_user(obj.Id, **updates)
            messagebox.showinfo("Success", "User updated")
            # Update the object attributes
            obj.Nom = nom
            obj.Prenom = prenom
            obj.email = email
            if hasattr(self, 'role_var'):
                obj.Role = self.role_var.get()
            if hasattr(self, 'mdp_entry') and self.mdp_entry.get():
                obj._mdp = self.mdp_entry.get()
            if obj.Id == self.gui.session_user.Id:
                # Update session user attributes
                self.gui.session_user.Nom = nom
                self.gui.session_user.Prenom = prenom
                self.gui.session_user.email = email
                if 'Role' in updates:
                    self.gui.session_user.Role = updates['Role']
                if 'Mdp' in updates:
                    self.gui.session_user._mdp = updates['Mdp']
                # Reload home to reflect changes
                self.gui.home.Con_reload()
            self.gui.browse.reload()
            self.reload()
        else:
            messagebox.showinfo("Info", "No changes made")

    def delete_account(self):
        obj = self.gui.selected_object
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete your account? This action cannot be undone."):
            # Double-check no current borrows
            borrows = self.gui.app.back.get_borrows(BorrowerId=obj.Id)
            current = [b for b in borrows if b.dateFinPret is None]
            if current:
                messagebox.showerror("Error", "Cannot delete account with active borrows.")
                return
            # Delete the user
            self.gui.app.back.remove_user(obj.Id)
            messagebox.showinfo("Success", "Account deleted successfully.")
            # Logout the user
            self.gui.logout()

    def BookDetails(self):
        # Display and edit book details
        obj = self.gui.selected_object
        self.widgets.append(tk.Label(self.frame, text=f"Details for {obj.titre}", font=(self.gui.font, 16)))
        # Titre
        self.widgets.append(tk.Label(self.frame, text="Titre:"))
        self.titre_entry = tk.Entry(self.frame)
        self.titre_entry.insert(0, obj.titre)
        self.widgets.append(self.titre_entry)
        # Auteur
        self.widgets.append(tk.Label(self.frame, text="Auteur:"))
        self.auteur_entry = tk.Entry(self.frame)
        self.auteur_entry.insert(0, obj.Auteur)
        self.widgets.append(self.auteur_entry)
        # Editeur
        self.widgets.append(tk.Label(self.frame, text="Editeur:"))
        self.editeur_entry = tk.Entry(self.frame)
        self.editeur_entry.insert(0, obj.Editeur)
        self.widgets.append(self.editeur_entry)
        # Categorie
        self.widgets.append(tk.Label(self.frame, text="Categorie:"))
        self.categorie_entry = tk.Entry(self.frame)
        self.categorie_entry.insert(0, obj.categorie)
        self.widgets.append(self.categorie_entry)
        # Description
        self.widgets.append(tk.Label(self.frame, text="Description: (max 500 characters)"))
        self.description_text = tk.Text(self.frame, height=5, wrap=tk.WORD)
        self.description_text.insert(tk.END, obj.description or "")
        self.widgets.append(self.description_text)
        # Limit to 500 characters
        def limit_description(event):
            content = self.description_text.get("1.0", tk.END).strip()
            if len(content) > 500:
                self.description_text.delete("1.0", tk.END)
                self.description_text.insert("1.0", content[:500])
        self.description_text.bind("<KeyRelease>", limit_description)
        # Nb exemplaires (display only, or update copies separately)
        self.widgets.append(tk.Label(self.frame, text="Nb Exemplaires:"))
        self.nb_entry = tk.Entry(self.frame)
        self.nb_entry.insert(0, str(obj.nb_exemplaires))
        self.widgets.append(self.nb_entry)
        # Save button
        self.save_book_btn = tk.Button(self.frame, text="Save Changes", command=self.save_book)
        self.widgets.append(self.save_book_btn)

    def save_book(self):
        obj = self.gui.selected_object
        titre = self.titre_entry.get()
        auteur = self.auteur_entry.get()
        editeur = self.editeur_entry.get()
        categorie = self.categorie_entry.get()
        description = self.description_text.get("1.0", tk.END).strip()
        nb = int(self.nb_entry.get()) if self.nb_entry.get().isdigit() else obj.nb_exemplaires
        updates = {}
        if titre != obj.titre:
            updates['titre'] = titre
        if auteur != obj.Auteur:
            updates['Auteur'] = auteur
        if editeur != obj.Editeur:
            updates['Editeur'] = editeur
        if categorie != obj.categorie:
            updates['categorie'] = categorie
        if description != (obj.description or ""):
            updates['description'] = description
        if nb != obj.nb_exemplaires:
            updates['nb_exemplaires'] = nb
        if updates:
            self.gui.app.back.edit_book(obj.id, **updates)
            messagebox.showinfo("Success", "Book updated")
            self.reload()
            self.gui.browse.reload()
            self.goTo("browse")
        else:
            messagebox.showinfo("Info", "No changes made")

    def BookCopyDetails(self):
        # Display book copy details
        obj = self.gui.selected_object
        self.widgets.append(tk.Label(self.frame, text=f"Details for Copy {obj.copyId} of {obj.titre}", font=(self.gui.font, 16)))
        # Book info (read-only)
        self.widgets.append(tk.Label(self.frame, text=f"Book: {obj.titre} by {obj.Auteur}"))
        self.widgets.append(tk.Label(self.frame, text=f"Status: {'Borrowed' if obj.isBorrowed else 'Available'}"))
        if obj.isBorrowed:
            borrower = self.gui.app.back.get_users(Id=obj.BorId)[0] if obj.BorId else None
            librarian = self.gui.app.back.get_users(Id=obj.LibId)[0] if obj.LibId else None
            self.widgets.append(tk.Label(self.frame, text=f"Borrower: {borrower.Nom} {borrower.Prenom}" if borrower else "Borrower: Unknown"))
            self.widgets.append(tk.Label(self.frame, text=f"Librarian: {librarian.Nom} {librarian.Prenom}" if librarian else "Librarian: Unknown"))
            self.widgets.append(tk.Label(self.frame, text=f"Borrow Date: {obj.debPret}"))
        # Perhaps allow changing borrower if librarian
        if self.gui.session_user and self.gui.session_user.Role == "Librairian":
            # Dropdown for borrower
            borrowers = self.gui.app.back.get_users(Role="Reader")
            borrower_names = [f"{u.Id}: {u.Nom} {u.Prenom}" for u in borrowers]
            self.borrower_var = tk.StringVar(value=f"{obj.BorId}: {borrower.Nom} {borrower.Prenom}" if obj.BorId and borrower else "Select Borrower")
            self.borrower_menu = tk.OptionMenu(self.frame, self.borrower_var, *borrower_names)
            self.widgets.append(tk.Label(self.frame, text="Change Borrower:"))
            self.widgets.append(self.borrower_menu)
            # Save button
            self.save_copy_btn = tk.Button(self.frame, text="Save Changes", command=self.save_copy)
            self.widgets.append(self.save_copy_btn)

    def save_copy(self):
        obj = self.gui.selected_object
        borrower_str = self.borrower_var.get()
        if borrower_str != "Select Borrower":
            bor_id = int(borrower_str.split(":")[0])
            if bor_id != obj.BorId:
                # Update borrowing
                borrow = self.gui.app.back.get_borrows(copyId=obj.copyId)[0] if obj.isBorrowed else None
                if borrow:
                    self.gui.app.back.edit_borrow(borrow.BorrowId, BorrowerId=bor_id)
                    messagebox.showinfo("Success", "Borrower updated")
                    self.reload()
                    self.gui.browse.reload()
                    self.goTo("browse")
                else:
                    messagebox.showerror("Error", "No borrowing record")
        else:
            messagebox.showinfo("Info", "No changes made")

    def BorrowingDetails(self):
        # Display borrowing details
        obj = self.gui.selected_object
        self.widgets.append(tk.Label(self.frame, text=f"Details for Borrowing {obj.BorrowId}", font=(self.gui.font, 16)))
        borrower = self.gui.app.back.get_users(Id=obj.BorrowerId)[0]
        librarian = self.gui.app.back.get_users(Id=obj.LibrairianId)[0]
        copy = self.gui.app.back.get_copies(copyId=obj.copyId)[0]
        self.widgets.append(tk.Label(self.frame, text=f"Book: {copy.titre} by {copy.Auteur}"))
        self.widgets.append(tk.Label(self.frame, text=f"Borrower: {borrower.Nom} {borrower.Prenom} mail:{borrower.email}"))
        self.widgets.append(tk.Label(self.frame, text=f"Librarian: {librarian.Nom} {librarian.Prenom}"))
        self.widgets.append(tk.Label(self.frame, text=f"Borrow Date: {obj.dateDebPret}"))
        self.widgets.append(tk.Label(self.frame, text=f"Return Date: {obj.dateFinPret or 'Not returned'}"))
        # Allow return if not returned and librarian
        if not obj.dateFinPret and self.gui.session_user and self.gui.session_user.Role == "Librairian":
            self.return_btn = tk.Button(self.frame, text="Return Book", command=self.return_book)
            self.widgets.append(self.return_btn)

    def return_book(self):
        obj = self.gui.selected_object
        self.gui.app.back.return_book(obj.BorrowId)
        messagebox.showinfo("Success", "Book returned")
        self.reload()
        self.gui.browse.reload()
        self.gui.borrowing.reload()
        self.goTo("browse")

    def reload(self):
        # Reload the page
        for widget in self.widgets:
            widget.destroy()
        self.widgets = []
        self.packed = False
        # Re-determine which details to show
        if isinstance(self.gui.selected_object, User):
            self.UserDetails()
        elif isinstance(self.gui.selected_object, Book):
            self.BookDetails()
        elif isinstance(self.gui.selected_object, BookCopy):
            self.BookCopyDetails()
        elif isinstance(self.gui.selected_object, Borrowing):
            self.BorrowingDetails()
    
class Credits(Window):
    def __init__(self, gui, window_name):
        super().__init__(gui, window_name)
        try:
            with open('credits.txt', 'r') as f:
                credits_text = f.read()
        except FileNotFoundError:
            credits_text = "Credits file not found."
        self.text_widget = tk.Text(self.frame, font='TkFixedFont', wrap=tk.NONE, state=tk.DISABLED, width=80, height=9)
        self.text_widget.insert(tk.END, credits_text)

    def pack(self):
        super().pack()
        self.text_widget.pack(fill=tk.BOTH, expand=True)
