"""Chương trình menu dòng lệnh màn hình bếp Jollibee. Chạy: python main.py"""
from man_hinh_bep import SCREEN_SIZE, make_board, add_order, finish, bench_window

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== JOLLIBEE - MÀN HÌNH BẾP =====")
    print("1. Xem màn hình")
    print("2. Thêm đơn")
    print("3. Bếp làm xong đơn")
    print("4. Đo ba cách giữ N đơn gần nhất")
    print("5. Thoát")


def view_menu(board):
    """Chức năng 1: hiển thị các đơn đang hiện trên màn hình."""
    for code, item in board.orders:
        print(f"{code} | {item}")
    print(f"Đang hiện {len(board.orders)}/{SCREEN_SIZE} đơn")


def add_menu(board):
    """Chức năng 2: thêm đơn mới và báo nếu có đơn cũ rời màn hình."""
    text = input("Món: ")
    try:
        order, dropped = add_order(board, text)
        print(f"Đã thêm {order[0]}: {order[1]}.")
        if dropped is not None:
            print(f"{dropped[0]} rời màn hình.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def finish_menu(board):
    """Chức năng 3: đánh dấu bếp đã làm xong một đơn trên màn hình."""
    text = input("Mã đơn: ")
    try:
        done_order = finish(board, text)
        print(f"Đã xong {done_order[0]}: {done_order[1]}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def benchmark_menu():
    """Chức năng 4: đo và in bảng so sánh ba cách giữ N phần tử gần nhất."""
    rows = bench_window(SIZES)
    print("n | del items[0] (ms) | cắt lát (ms) | deque (ms)")
    for n, ms_del, ms_slice, ms_deque in rows:
        print(f"{n} | {ms_del:.2f} | {ms_slice:.2f} | {ms_deque:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    board = make_board()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            view_menu(board)
        elif choice == "2":
            add_menu(board)
        elif choice == "3":
            finish_menu(board)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Bếp đóng ca. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
