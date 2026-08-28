#!/bin/bash

# Kiểm tra quyền root
if [[ $EUID -ne 0 ]]; then
   echo "Only root can run this script." 
   exit 1
fi

# Khai báo danh sách user và public key (Sử dụng associative array trong Bash)
declare -A info_user=(
    ["danlinhqn"]="ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDMnl2rjHbdfYMt1XyA3nIxoKCgZ+SU9HOXEAKH7JaGP0TVzqXnmIol43vTslFgx0kFGyYWTQjjO/K7LAzNr7B4GFXZ5GpIkybJgNTEuSfAgtgy7cdRGrcNFMevTZzATVHpBVzPqzPw71t079C3UQvesZdtMsf44b4Rvyrd+C1PipRJX9lbJ54NfmRjLVk4sR8TxjqgwZrjzyQeh9P8GDJkG29bYI6oKsk3AHIABou+p0fW3jxZXpnAA1Vqzuu8265FCxvGvAje9wz7xl1c6dNS37Xx9W5bY72RIzxtouWuXPCHTSdxteG4I9nbWunUI0ezLtv6DevYV2AYDK4T0GkHn/yiClEkoQZThzzrnWwdKDAmga1j5/aVADn26hAQBDuq70B/w2uXaeWAs8zmpR3JVWOWnzKqJ39/txSJ5lKI53G57avfcckAZHVvFk3+E2tSsh6jSfpZxf6x8RuPM5VbDwWqkyoB2Yr+8cN68pppyEbjLF+8wBr8Vg7jDBrBqn8ik+UP7VSs/Wa8EAZkXMatcgBC7JV9p/fKOswTQfJYIvE/mC9W0mB8l5Y5O1r1DzepWkZBzC8aSoYjmm6KEDEV5Y5j8wNOXG6jGsTbGcg8N0r0gKA/cWIuD1ZTd4n/d8pFTp5gbfrHO4Hx1S1CkkVdi1xiqA6ZmDR/1dVuWxdtvw== lucaslaptop@be.com"
)

for username in "${!info_user[@]}"; do
    pubkey="${info_user[$username]}"
    echo "Create user $username with default/random password..."

    # Tạo mật khẩu ngẫu nhiên 15 ký tự và mã hóa dạng crypt
    rand_pass=$(tr -dc 'A-Za-z0-9' </dev/urandom | head -c 15)
    enc_pass=$(openssl passwd -crypt "$rand_pass")

    # Tạo user kèm theo thư mục home và shell /bin/bash
    useradd -m -s /bin/bash -p "$enc_pass" "$username"
    if [ $? -ne 0 ]; then
        echo "Create user $username failed."
        continue
    fi
    echo "Create user $username successful."

    # Cấu hình thư mục .ssh và public key
    home_path="/home/$username/.ssh"
    mkdir -p "$home_path"
    chmod 700 "$home_path"

    file_keys="$home_path/authorized_keys"
    echo "$pubkey" > "$file_keys"
    chmod 600 "$file_keys"

    # Phân quyền sở hữu thư mục .ssh cho user vừa tạo
    chown -R "$username:$username" "$home_path"
    echo "Add pubkey for $username successful."

    # Cấp quyền sudo (NOPASSWD)
    echo "$username ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers
    echo "Grant sudoer permission for $username successful."

    echo "---------------------------------------"
done