-- SQLite
UPDATE borrowings SET dateDebPret = date('now', '-15 days') WHERE BorrowId = 2;
SELECT BorrowId, copyId, BorrowerId, LibrairianId, dateDebPret, dateFinPret
FROM borrowings;