"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    seen_pairs = set()
    device_accounts = {}

    for raw_account, raw_device in logins:
        account = raw_account.strip().upper()
        device = raw_device.strip().upper()
        pair = (account, device)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        device_accounts.setdefault(device, []).append(account)

    return {
        device: accounts
        for device, accounts in device_accounts.items()
        if len(accounts) >= limit
    }


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    grouped = shared_devices(logins, limit)
    result = []
    seen_accounts = set()
    for accounts in grouped.values():
        for account in accounts:
            if account not in seen_accounts:
                seen_accounts.add(account)
                result.append(account)
    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    grouped = shared_devices(logins, limit)
    if not grouped:
        return ["Không có thiết bị đáng ngờ"]
    lines = []
    for device, accounts in grouped.items():
        lines.append(f"Thiết bị {device}: {len(accounts)} tài khoản ({', '.join(accounts)})")
    return lines


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)