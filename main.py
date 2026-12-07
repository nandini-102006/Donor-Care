
from database import connect_db, create_table
from datetime import datetime



def add_donor():
    print("\n--- ADD NEW DONOR ---")

    name = input("Enter Name: ")

    while True:
        try:
            age = int(input("Enter Age: "))
            if 18 <= age <= 65:
                break
            else:
                print("Age must be between 18 and 65!")
        except ValueError:
            print("Please enter a valid number!")

    gender = input("Enter Gender: ")

    while True:
        blood_group = input("Enter Blood Group: ").upper()
        if blood_group in ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]:
            break
        else:
            print("Invalid Blood Group! Try Again.")

    while True:
        phone = input("Enter Phone Number: ")
        if phone.isdigit() and len(phone) == 10:
            break
        else:
            print("Phone number must contain 10 digits!")

    city = input("Enter City: ")

    while True:
        last_donation = input("Last Donation Date (YYYY-MM-DD): ")
        try:
            datetime.strptime(last_donation, "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid Date! Please enter YYYY-MM-DD format.")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO donors
        (name, age, gender, blood_group, phone, city, last_donation)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, age, gender, blood_group, phone, city, last_donation))

    conn.commit()
    conn.close()

    print("\nDonor Added Successfully!")

def view_donors():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM donors")
    donors = cursor.fetchall()

    print("\n========== ALL DONORS ==========")

    if not donors:
        print("No Donors Found!")
    else:
        for donor in donors:
            print("\nDonor ID:", donor[0])
            print("Name:", donor[1])
            print("Age:", donor[2])
            print("Gender:", donor[3])
            print("Blood Group:", donor[4])
            print("Phone:", donor[5])
            print("City:", donor[6])
            print("Last Donation:", donor[7])
            print("Availability:", donor[8])

    conn.close()
    
def search_donor():
    print("\n========== SEARCH DONOR ==========")

    donor_id = input("Enter Donor ID: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM donors WHERE donor_id = ?",
        (donor_id,)
    )

    donor = cursor.fetchone()

    if donor:
        print("\nDonor Found!")
        print("Donor ID:", donor[0])
        print("Name:", donor[1])
        print("Age:", donor[2])
        print("Gender:", donor[3])
        print("Blood Group:", donor[4])
        print("Phone:", donor[5])
        print("City:", donor[6])
        print("Last Donation:", donor[7])
        print("Availability:", donor[8])
    else:
        print("Donor Not Found!")

    conn.close()
    
def search_by_blood_group():
    print("\n===== SEARCH BY BLOOD GROUP =====")

    blood_group = input("Enter Blood Group: ").upper()

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM donors WHERE blood_group = ?",
        (blood_group,)
    )

    donors = cursor.fetchall()

    if donors:
        print("\nDonors Found:")
        for donor in donors:
            print("\nDonor ID:", donor[0])
            print("Name:", donor[1])
            print("Blood Group:", donor[4])
            print("Phone:", donor[5])
            print("City:", donor[6])
            print("Availability:", donor[8])
    else:
        print("No Donor Found for this Blood Group!")

    conn.close()
    
def update_donor():
    print("\n===== UPDATE DONOR =====")

    donor_id = input("Enter Donor ID to Update: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM donors WHERE donor_id = ?",
        (donor_id,)
    )

    donor = cursor.fetchone()

    if donor:
        print("Donor Found!")
        name = input("Enter New Name: ")
        age = int(input("Enter New Age: "))
        gender = input("Enter New Gender: ")
        blood_group = input("Enter New Blood Group: ").upper()
        phone = input("Enter New Phone: ")
        city = input("Enter New City: ")
        last_donation = input("Enter New Donation Date: ")

        cursor.execute("""
            UPDATE donors
            SET name=?, age=?, gender=?, blood_group=?,
                phone=?, city=?, last_donation=?
            WHERE donor_id=?
        """, (name, age, gender, blood_group, phone,
              city, last_donation, donor_id))

        conn.commit()
        print("Donor Updated Successfully!")

    else:
        print("Donor Not Found!")

    conn.close()
    
def delete_donor():
    print("\n===== DELETE DONOR =====")

    donor_id = input("Enter Donor ID to Delete: ")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM donors WHERE donor_id = ?",
        (donor_id,)
    )

    donor = cursor.fetchone()

    if donor:
        print("Donor Found:", donor[1])

        confirm = input("Are you sure you want to delete? (yes/no): ")

        if confirm.lower() == "yes":
            cursor.execute(
                "DELETE FROM donors WHERE donor_id = ?",
                (donor_id,)
            )

            conn.commit()
            print("Donor Deleted Successfully!")
        else:
            print("Deletion Cancelled!")

    else:
        print("Donor Not Found!")

    conn.close()

    
def blood_group_statistics():
    print("\n===== BLOOD GROUP STATISTICS =====")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT blood_group, COUNT(*)
        FROM donors
        GROUP BY blood_group
    """)

    results = cursor.fetchall()

    if results:
        for group, count in results:
            print(group, ":", count, "Donors")
    else:
        print("No Donor Records Found!")

    conn.close()



def main():
    create_table()

    while True:
        print("\n================================")
        print("   BLOOD DONOR MANAGEMENT SYSTEM")
        print("================================")
        print("1. Add New Donor")
        print("2. View All Donors")
        print("3. Search Donor")
        print("4. Search by Blood Group")
        print("5. Update Donor")
        print("6. Delete Donor")
        print("7. Blood Group Statistics")
        print("8. Exit")

        choice = input("\nEnter Your Choice: ")

        if choice == "1":
            add_donor()
        elif choice == "2":
            view_donors()
        elif choice == "3":
            search_donor()
        elif choice == "4":
            search_by_blood_group()
        elif choice == "5":
            update_donor()
        elif choice == "6":
            delete_donor()
        elif choice == "7":
            blood_group_statistics()
        elif choice == "8":
            print("Thank You for Using Our System!")
            break
        else:
            print("Invalid Choice! Try Again!")


if __name__ == "__main__":
    main()
