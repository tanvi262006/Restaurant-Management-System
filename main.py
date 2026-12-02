from database import create_tables
from restaurant import (
    add_menu_item,
    view_menu,
    update_menu_price,
    register_customer,
    place_order,
    view_orders,
    generate_bill,
    daily_sales_report
)

def main():
    create_tables()

    while True:
        print("\n========================================")
        print("      RESTAURANT MANAGEMENT SYSTEM")
        print("========================================")
        print("1. Add Food Menu Item")
        print("2. View Food Menu")
        print("3. Update Menu Item Price")
        print("4. Register Customer")
        print("5. Place Customer Order")
        print("6. View All Orders")
        print("7. Generate Bill")
        print("8. Daily Sales Report")
        print("9. Exit")

        choice = input("Enter Your Choice (1-9): ").strip()

        if choice == "1":
            add_menu_item()
        elif choice == "2":
            view_menu()
        elif choice == "3":
            update_menu_price()
        elif choice == "4":
            register_customer()
        elif choice == "5":
            place_order()
        elif choice == "6":
            view_orders()
        elif choice == "7":
            generate_bill()
        elif choice == "8":
            daily_sales_report()
        elif choice == "9":
            print("Thank You for Using Restaurant Management System!")
            break
        else:
            print("Invalid Choice! Please Select 1 to 9.")

if __name__ == "__main__":
    main()