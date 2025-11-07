from .imports import *

class Backend:
    """
    Classe principale pour gérer la logique métier et l'interaction avec la base de données.
    """
    def __init__(self, app):
        print("Arrière-plan: Initialisation de l'arrière-plan")
        self.app = app
        self.db_controller = DBController(self.app)
        self.db_controller.setup()
        print("Backend: Backend initialized")
        print("Arrière-plan: Arrière-plan initialisé")

    # Delegation methods to DBController
    def add_user(self, user):
        print(f"Backend: Adding user {user.Nom} {user.Prenom}")
        self.db_controller.add_user(user)
        print(f"Backend: User {user.Nom} {user.Prenom} added")

    def add_book(self, book):
        print(f"Backend: Adding book {book.titre}")
        self.db_controller.add_book(book)
        print(f"Backend: Book {book.titre} added")

    def add_book_copy(self, book_copy):
        print(f"Backend: Adding book copy for book ID {book_copy.id}")
        self.db_controller.add_book_copy(book_copy)
        print(f"Backend: Book copy added")

    def edit_user(self, user_id, **kwargs):
        print(f"Backend: Editing user ID {user_id} with {kwargs}")
        self.db_controller.edit_user(user_id, **kwargs)
        print(f"Backend: User ID {user_id} edited")

    def edit_book(self, book_id, **kwargs):
        print(f"Backend: Editing book ID {book_id} with {kwargs}")
        self.db_controller.edit_book(book_id, **kwargs)
        print(f"Backend: Book ID {book_id} edited")

    def edit_book_copy(self, copy_id, **kwargs):
        print(f"Backend: Editing book copy ID {copy_id} with {kwargs}")
        self.db_controller.edit_book_copy(copy_id, **kwargs)
        print(f"Backend: Book copy ID {copy_id} edited")

    def remove_user(self, user_id):
        print(f"Backend: Removing user ID {user_id}")
        self.db_controller.remove_user(user_id)
        print(f"Backend: User ID {user_id} removed")

    def remove_book(self, book_id):
        print(f"Backend: Removing book ID {book_id}")
        self.db_controller.remove_book(book_id)
        print(f"Backend: Book ID {book_id} removed")

    def remove_book_copy(self, copy_id):
        print(f"Backend: Removing book copy ID {copy_id}")
        self.db_controller.remove_book_copy(copy_id)
        print(f"Backend: Book copy ID {copy_id} removed")

    def borrow_book(self, copy_id, borrower_id, librarian_id):
        print(f"Backend: Borrowing book copy ID {copy_id} by user ID {borrower_id}, librarian ID {librarian_id}")
        self.db_controller.borrow_book(copy_id, borrower_id, librarian_id)
        print(f"Backend: Book copy ID {copy_id} borrowed")

    def edit_borrow(self, borrow_id, **kwargs):
        print(f"Backend: Editing borrow ID {borrow_id} with {kwargs}")
        self.db_controller.edit_borrow(borrow_id, **kwargs)
        print(f"Backend: Borrow ID {borrow_id} edited")

    def return_book(self, borrow_id):
        print(f"Backend: Returning book for borrow ID {borrow_id}")
        self.db_controller.return_book(borrow_id)
        print(f"Backend: Book for borrow ID {borrow_id} returned")

    def get_users(self, **kwargs):
        print(f"Backend: Getting users with filters {kwargs}")
        users = self.db_controller.get_users(**kwargs)
        print(f"Backend: Retrieved {len(users)} users")
        return users

    def get_books(self, **kwargs):
        print(f"Backend: Getting books with filters {kwargs}")
        books = self.db_controller.get_books(**kwargs)
        print(f"Backend: Retrieved {len(books)} books")
        return books

    def get_copies(self, **kwargs):
        print(f"Backend: Getting copies with filters {kwargs}")
        copies = self.db_controller.get_copies(**kwargs)
        print(f"Backend: Retrieved {len(copies)} copies")
        return copies

    def get_borrows(self, **kwargs):
        print(f"Backend: Getting borrows with filters {kwargs}")
        borrows = self.db_controller.get_borrows(**kwargs)
        print(f"Backend: Retrieved {len(borrows)} borrows")
        return borrows

    def get_available_books(self):
        print("Backend: Getting available books")
        books = self.db_controller.get_available_books()
        print(f"Backend: Retrieved {len(books)} available books")
        return books

    def get_stats(self):
        print("Backend: Getting stats")
        stats = self.db_controller.get_stats()
        print(f"Backend: Stats retrieved: {stats}")
        return stats

class DBController:
    def __init__(self, app):
        self.app = app
        self.conn = None
        self.cursor = None

    def setup(self):
        db_path = self.app.settings.get('database', {}).get('path', 'library.db')
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        # Create tables if not exist
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                Nom TEXT NOT NULL,
                Prenom TEXT NOT NULL,
                email TEXT,
                Mdp TEXT,
                Role TEXT NOT NULL
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL,
                Auteur TEXT NOT NULL,
                Editeur TEXT NOT NULL,
                categorie TEXT NOT NULL,
                description TEXT,
                nb_exemplaires INTEGER DEFAULT 0,
                statut TEXT DEFAULT 'disponible'
            )
        ''')
        # Add description column if not exists (for backward compatibility)
        try:
            self.cursor.execute('ALTER TABLE books ADD COLUMN description TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS book_copies (
                copyId INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER,
                isBorrowed BOOLEAN DEFAULT FALSE,
                BorId INTEGER,
                FOREIGN KEY (book_id) REFERENCES books(id),
                FOREIGN KEY (BorId) REFERENCES borrowings(BorrowId)
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS borrowings (
                BorrowId INTEGER PRIMARY KEY AUTOINCREMENT,
                copyId INTEGER,
                BorrowerId INTEGER,
                LibrairianId INTEGER,
                dateDebPret DATE NOT NULL,
                dateFinPret DATE,
                FOREIGN KEY (copyId) REFERENCES book_copies(copyId),
                FOREIGN KEY (BorrowerId) REFERENCES users(Id),
                FOREIGN KEY (LibrairianId) REFERENCES users(Id)
            )
        ''')
        self.conn.commit()
        self.seed()

    def seed(self):
        # Check if database is already seeded
        self.cursor.execute('SELECT COUNT(*) FROM users')
        if self.cursor.fetchone()[0] > 0:
            return  # Already seeded

        print("Seeding database with sample data...")

        # Seed users
        librarian = Librairian("Admin", "Admin", "admin@library.com", Mdp="admin")
        self.add_user(librarian)

        reader1 = Reader("John", "Doe", "john@example.com", Mdp="pass")
        self.add_user(reader1)

        reader2 = Reader("Jane", "Smith", "jane@example.com", Mdp="pass")
        self.add_user(reader2)

        # Seed books
        book1 = Book(titre="1984", Auteur="George Orwell", Editeur="Secker & Warburg", categorie="Dystopian", nb_exemplaires=2, description="A dystopian novel set in a totalitarian society where surveillance is omnipresent, truth is manipulated,\n and individual freedom is suppressed under the watchful eye of Big Brother.")
        self.add_book(book1)

        book2 = Book(titre="To Kill a Mockingbird", Auteur="Harper Lee", Editeur="J. B. Lippincott & Co.", categorie="Fiction", nb_exemplaires=1, description="A classic American novel set in the 1930s in the fictional town of Maycomb, Alabama.\n It explores themes of racism, injustice, and moral growth through the eyes of young Scout Finch, as her father, Atticus, defends a black man accused of raping a white woman.")
        self.add_book(book2)

        book3 = Book(titre="The Great Gatsby", Auteur="F. Scott Fitzgerald", Editeur="Charles Scribner's Sons", categorie="Fiction", nb_exemplaires=3, description="A novel set in the summer of 1922 that critiques the American Dream through the life of Jay Gatsby,\ a mysterious millionaire who throws lavish parties in pursuit of his lost love, Daisy Buchanan, amidst the excesses of the Jazz Age.")
        self.add_book(book3)

        bookChaos = Book(titre="Book Of Chaos", Auteur="Yt' Ran", Editeur="Henin Tsoa", categorie="Horreur", nb_exemplaires=13, description="An ancient tome shrouded in mystery, said to unlock the paths of destiny while unleashing\n uncontrollable chaos upon those who dare to read its forbidden pages.")
        self.add_book(bookChaos)

        # Seed a borrowing
        copies = self.get_copies(book_id=book1.id, isBorrowed=False)
        if copies:
            self.borrow_book(copies[0].copyId, reader1.Id, librarian.Id)

        print("Database seeded successfully.")

    def close(self):
        if self.conn:
            self.conn.close()

    # SETTERS : Sets or Alters Objects in Database
    def add_user(self, user):
        if not isinstance(user, User):
            raise ValueError("Invalid user object")
        self.cursor.execute('''
            INSERT INTO users (Nom, Prenom, email, Mdp, Role)
            VALUES (?, ?, ?, ?, ?)
        ''', (user.Nom, user.Prenom, user.email, user._mdp, user.Role))
        self.conn.commit()
        user.Id = self.cursor.lastrowid

    def add_book(self, book):
        if not isinstance(book, Book):
            raise ValueError("Invalid book object")
        # Insert book with nb_exemplaires=0 initially to avoid doubling during copy addition
        self.cursor.execute('''
            INSERT INTO books (titre, Auteur, Editeur, categorie, description, nb_exemplaires, statut)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (book.titre, book.Auteur, book.Editeur, book.categorie, book.description, 0, book.statut))
        self.conn.commit()
        book.id = self.cursor.lastrowid
        # Automatically create copies, each will increment nb_exemplaires
        for _ in range(book.nb_exemplaires):
            copy = BookCopy(id=book.id, titre=book.titre, Auteur=book.Auteur, Editeur=book.Editeur, categorie=book.categorie, description=book.description, nb_exemplaires=0)  # nb_exemplaires will be updated
            self.add_book_copy(copy)

    def add_book_copy(self, book_copy):
        if not isinstance(book_copy, BookCopy):
            raise ValueError("Invalid book copy object")
        self.cursor.execute('''
            INSERT INTO book_copies (book_id, isBorrowed, BorId)
            VALUES (?, ?, ?)
        ''', (book_copy.id, book_copy.isBorrowed, book_copy.borrowing))
        self.conn.commit()
        book_copy.copyId = self.cursor.lastrowid
        # Update book's nb_exemplaires
        self.cursor.execute('UPDATE books SET nb_exemplaires = nb_exemplaires + 1 WHERE id = ?', (book_copy.id,))
        self.conn.commit()

    def edit_user(self, user_id, **kwargs):
        set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [user_id]
        self.cursor.execute(f'UPDATE users SET {set_clause} WHERE Id = ?', values)
        self.conn.commit()

    def edit_book(self, book_id, **kwargs):
        # Handle cascading updates for nb_exemplaires first
        if 'nb_exemplaires' in kwargs:
            new_nb = kwargs['nb_exemplaires']
            # Get current count of copies
            self.cursor.execute('SELECT COUNT(*) FROM book_copies WHERE book_id = ?', (book_id,))
            current_count = self.cursor.fetchone()[0]
            if new_nb > current_count:
                # Add new copies
                book = self.get_books(id=book_id)[0]
                for _ in range(new_nb - current_count):
                    copy = BookCopy(id=book.id, titre=book.titre, Auteur=book.Auteur, Editeur=book.Editeur, categorie=book.categorie, description=book.description, nb_exemplaires=book.nb_exemplaires)
                    self.add_book_copy(copy)
            elif new_nb < current_count:
                # Remove excess copies (only not borrowed)
                excess = current_count - new_nb
                self.cursor.execute('SELECT copyId FROM book_copies WHERE book_id = ? AND isBorrowed = FALSE LIMIT ?', (book_id, excess))
                copy_ids = [row[0] for row in self.cursor.fetchall()]
                for copy_id in copy_ids:
                    self.remove_book_copy(copy_id)
            # After operations, get actual count
            self.cursor.execute('SELECT COUNT(*) FROM book_copies WHERE book_id = ?', (book_id,))
            actual_count = self.cursor.fetchone()[0]
            kwargs['nb_exemplaires'] = actual_count
            if actual_count == 0:
                self.remove_book(book_id)
                return  # Book removed, no need to update
        # Now update the book with the adjusted kwargs
        if kwargs:
            set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
            values = list(kwargs.values()) + [book_id]
            self.cursor.execute(f'UPDATE books SET {set_clause} WHERE id = ?', values)
            self.conn.commit()

    def edit_book_copy(self, copy_id, **kwargs):
        set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [copy_id]
        self.cursor.execute(f'UPDATE book_copies SET {set_clause} WHERE copyId = ?', values)
        self.conn.commit()

    def remove_user(self, user_id):
        self.cursor.execute('DELETE FROM users WHERE Id = ?', (user_id,))
        self.conn.commit()

    def remove_book(self, book_id):
        # Remove associated copies and borrows
        self.cursor.execute('DELETE FROM book_copies WHERE book_id = ?', (book_id,))
        self.cursor.execute('DELETE FROM borrowings WHERE copyId IN (SELECT copyId FROM book_copies WHERE book_id = ?)', (book_id,))
        self.cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
        self.conn.commit()

    def remove_book_copy(self, copy_id):
        self.cursor.execute('DELETE FROM borrowings WHERE copyId = ?', (copy_id,))
        self.cursor.execute('DELETE FROM book_copies WHERE copyId = ?', (copy_id,))
        # Update book's nb_exemplaires
        self.cursor.execute('SELECT book_id FROM book_copies WHERE copyId = ?', (copy_id,))
        book_id_row = self.cursor.fetchone()
        if book_id_row:
            book_id = book_id_row[0]
            self.cursor.execute('UPDATE books SET nb_exemplaires = nb_exemplaires - 1 WHERE id = ?', (book_id,))
            # Check if no more copies, remove the book
            self.cursor.execute('SELECT nb_exemplaires FROM books WHERE id = ?', (book_id,))
            nb_row = self.cursor.fetchone()
            if nb_row and nb_row[0] == 0:
                self.remove_book(book_id)

    def borrow_book(self, copy_id, borrower_id, librarian_id):
        # Check if copy is available
        self.cursor.execute('SELECT isBorrowed FROM book_copies WHERE copyId = ?', (copy_id,))
        row = self.cursor.fetchone()
        if not row or row[0]:
            raise ValueError("Book copy not available")
        # Check roles
        self.cursor.execute('SELECT Role FROM users WHERE Id = ?', (borrower_id,))
        borrower_row = self.cursor.fetchone()
        if not borrower_row or borrower_row[0] != 'Reader':
            raise ValueError("Invalid borrower")
        self.cursor.execute('SELECT Role FROM users WHERE Id = ?', (librarian_id,))
        librarian_row = self.cursor.fetchone()
        if not librarian_row or librarian_row[0] != 'Librairian':
            raise ValueError("Invalid librarian")
        # Insert borrow
        today = datetime.date.today()
        self.cursor.execute('''
            INSERT INTO borrowings (copyId, BorrowerId, LibrairianId, dateDebPret)
            VALUES (?, ?, ?, ?)
        ''', (copy_id, borrower_id, librarian_id, today))
        borrowing_id = self.cursor.lastrowid
        # Update copy
        self.cursor.execute('''
            UPDATE book_copies SET isBorrowed = TRUE, BorId = ? WHERE copyId = ?
        ''', (borrowing_id, copy_id))
        self.conn.commit()

    def edit_borrow(self, borrow_id, **kwargs):
        set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [borrow_id]
        self.cursor.execute(f'UPDATE borrowings SET {set_clause} WHERE BorrowId = ?', values)
        self.conn.commit()

    def return_book(self, borrow_id):
        self.cursor.execute('SELECT copyId, dateDebPret FROM borrowings WHERE BorrowId = ?', (borrow_id,))
        row = self.cursor.fetchone()
        if not row:
            raise ValueError("Borrow not found")
        copy_id, date_deb = row
        today = datetime.date.today()
        self.cursor.execute('UPDATE borrowings SET dateFinPret = ? WHERE BorrowId = ?', (today, borrow_id))
        self.cursor.execute('UPDATE book_copies SET isBorrowed = FALSE, BorId = NULL WHERE copyId = ?', (copy_id,))
        # Check penalty
        if (today - datetime.date.fromisoformat(date_deb)).days > 14:
            print("Penalty: Book returned late.")
        self.conn.commit()

    def _build_query(self, base_query, **kwargs):
        """
        Builds a SQL query by appending WHERE clauses for filtering and ORDER BY for sorting.

        Args:
            base_query (str): The base SQL query string, e.g., 'SELECT * FROM users'
            **kwargs: Keyword arguments for filtering (key=value pairs) and sorting (sort_by=column_name)

        Returns:
            tuple: (modified_query, values_list)

        Example:
            query, values = _build_query('SELECT * FROM users', Role='Reader', sort_by='Nom')
            # query: 'SELECT * FROM users WHERE Role = ? ORDER BY Nom'
            # values: ['Reader']
        """
        sort_by = kwargs.pop('sort_by', None)
        where_clauses = []
        values = []
        for key, value in kwargs.items():
            where_clauses.append(f"{key} = ?")
            values.append(value)
        if where_clauses:
            base_query += " WHERE " + " AND ".join(where_clauses)
        if sort_by:
            base_query += f" ORDER BY {sort_by}"
        return base_query, values

    # GETTERS : Returns data from database in List of Objects
    def get_users(self, **kwargs):
        query, values = self._build_query('SELECT * FROM users', **kwargs)
        self.cursor.execute(query, values)
        rows = self.cursor.fetchall()
        return [User(row[1], row[2], row[3], row[0], row[4], row[5]) for row in rows]

    def get_books(self, **kwargs):
        query, values = self._build_query('SELECT * FROM books', **kwargs)
        self.cursor.execute(query, values)
        rows = self.cursor.fetchall()
        return [Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]) for row in rows]

    def get_copies(self, **kwargs):
        base_query = '''
            SELECT bc.copyId, bc.book_id, bc.isBorrowed, bc.BorId, b.titre, b.Auteur, b.Editeur, b.categorie, b.description, b.nb_exemplaires, br.BorrowerId, br.LibrairianId, br.dateDebPret
            FROM book_copies bc
            LEFT JOIN books b ON bc.book_id = b.id
            LEFT JOIN borrowings br ON bc.BorId = br.BorrowId
        '''
        where_clauses = []
        values = []
        for key, value in kwargs.items():
            if key == 'copyId':
                where_clauses.append('bc.copyId = ?')
            elif key == 'book_id':
                where_clauses.append('bc.book_id = ?')
            elif key == 'isBorrowed':
                where_clauses.append('bc.isBorrowed = ?')
            elif key == 'BorId':
                where_clauses.append('bc.BorId = ?')
            else:
                where_clauses.append(f'bc.{key} = ?')  # Default to bc
            values.append(value)
        if where_clauses:
            base_query += ' WHERE ' + ' AND '.join(where_clauses)
        self.cursor.execute(base_query, values)
        rows = self.cursor.fetchall()
        return [BookCopy(row[1], row[4], row[5], row[6], row[7], row[8], row[9], row[0], row[10], row[11], row[12], row[3]) for row in rows]

    def get_borrows(self, **kwargs):
        query, values = self._build_query('SELECT * FROM borrowings', **kwargs)
        self.cursor.execute(query, values)
        rows = self.cursor.fetchall()
        return [Borrowing(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows]

    def get_available_books(self):
        self.cursor.execute('''
            SELECT DISTINCT b.* FROM books b
            JOIN book_copies bc ON b.id = bc.book_id
            WHERE bc.isBorrowed = FALSE
        ''')
        rows = self.cursor.fetchall()
        return [Book(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]) for row in rows]

    # Statistics
    def get_stats(self):
        self.cursor.execute('SELECT COUNT(*) FROM books')
        total_books = self.cursor.fetchone()[0]
        self.cursor.execute('SELECT COUNT(*) FROM users')
        total_users = self.cursor.fetchone()[0]
        self.cursor.execute('SELECT COUNT(*) FROM borrowings WHERE dateFinPret IS NULL')
        borrowed_books = self.cursor.fetchone()[0]
        return {"total_books": total_books, "total_users": total_users, "borrowed_books": borrowed_books}

""" DATA MODEL CLASSES"""
class Book:
    def __init__(self, id=None, titre=None, Auteur=None, Editeur=None, categorie=None, description=None, nb_exemplaires=0, statut=None):
        self.id = id
        self.titre = titre
        self.Auteur = Auteur
        self.Editeur = Editeur
        self.categorie = categorie
        self.description = description
        self.nb_exemplaires = int(nb_exemplaires or 0)
        self.statut = statut if statut is not None else ("disponible" if self.nb_exemplaires > 0 else "emprunté")

class BookCopy(Book):
    def __init__(self, id=None, titre=None, Auteur=None, Editeur=None, categorie=None, description=None, nb_exemplaires=0, copyId=None, BorrowerId=None, LibrairianId=None, dateDebutPret=None, BorrowingId=None):
        super().__init__(id, titre, Auteur, Editeur, categorie, description, nb_exemplaires)
        self.copyId = copyId
        self.BorId = BorrowerId
        self.LibId = LibrairianId
        self.debPret = dateDebutPret
        self.borrowing = BorrowingId
        self.isBorrowed = BorrowerId is not None and LibrairianId is not None
        if self.isBorrowed and dateDebutPret is None:
            self.debPret = datetime.date.today()

class Borrowing:
    def __init__(self, BorrowId, copyId, BorrowerId, LibrairianId, dateDebPret, dateFinPret):
        self.BorrowId = BorrowId
        self.copyId = copyId
        self.BorrowerId = BorrowerId
        self.LibrairianId = LibrairianId
        self.dateDebPret = dateDebPret
        self.dateFinPret = dateFinPret

class User:
    def __init__(self, Nom, Prenom, email=None, Id=None, Mdp=None, Role=None):
        self.Id = Id
        self.Nom = Nom
        self.Prenom = Prenom
        self.email = email
        self._mdp = Mdp
        self.Role = Role

    def checkPassword(self, mdp):
        return self._mdp == mdp

class Reader(User):
    def __init__(self, Nom, Prenom, email=None, Id=None, Mdp=None):
        super().__init__(Nom, Prenom, email, Id, Mdp, "Reader")

class Librairian(User):
    def __init__(self, Nom, Prenom, email=None, Id=None, Mdp=None):
        super().__init__(Nom, Prenom, email, Id, Mdp, "Librairian")


