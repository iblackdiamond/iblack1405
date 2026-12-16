# iBlack WebKit 0.1 · Linux

Πρωτότυπο browser μίας καρτέλας με GTK 3 και WebKitGTK. Χρησιμοποιεί τη βιβλιοθήκη WebKitGTK της διανομής. Ο πηγαίος κώδικας της μηχανής βρίσκεται στο [WebKit](https://github.com/WebKit/WebKit). Το iBlack WebKit δεν χρειάζεται αρχεία firmware και δεν εκτελείται απευθείας σε PS4.

## Εκκίνηση σε Ubuntu 24.04 με γραφικό περιβάλλον

Άνοιξε τερματικό και εκτέλεσε

```bash
sudo apt update
sudo apt install git python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1
git clone https://github.com/iblackdiamond/iblack1405.git
cd iblack1405
/usr/bin/python3 browser.py
```

Η αρχική σελίδα είναι τοπική. Δοκίμασε το example.org και μετά το Alt+Αριστερά για επιστροφή. Οι αναζητήσεις αποστέλλονται στο DuckDuckGo με Enter. Για τοπικό διακομιστή χωρίς HTTPS δώσε ρητά http://localhost:8000.

| Πλήκτρα | Ενέργεια |
|---|---|
| Ctrl+L | Επιλογή διεύθυνσης |
| Alt+Αριστερά / Δεξιά | Πίσω / Μπροστά |
| Alt+Home | Αρχική |
| Ctrl+R ή F5 | Ανανέωση |
| Esc | Διακοπή φόρτωσης |
| Ctrl+Q | Έξοδος |

## Ανάπτυξη

Το browser.py περιέχει το παράθυρο, το navigation.py την επεξεργασία διευθύνσεων και το home.html την αρχική σελίδα.
Εκτέλεσε `/usr/bin/python3 -m unittest -v` για τις δοκιμές διευθύνσεων και `/usr/bin/python3 browser.py --smoke` για έλεγχο φόρτωσης της αρχικής σελίδας.
Το GitHub Actions εκτελεί τους ελέγχους σε Ubuntu με εικονική οθόνη.

Πειραματική έκδοση για δοκιμές. Δεν περιλαμβάνει διαχείριση λήψεων, αναδυόμενων παραθύρων ή αποθηκευμένων κωδικών.
