# AWS IP Ranges Lookup Tool

Tool Python untuk melihat dan mengekspor IP ranges dari AWS berdasarkan service dan region.

## Instalasi

Install dependencies yang dibutuhkan:

```bash
pip install requests
```

## Penggunaan

### 1. Lihat Semua Service

Menampilkan daftar semua service AWS beserta jumlah IP ranges:

```bash
python aws_services.py
```

Output:

```
==============================================================
Total Service: 50
Total IP Ranges: 15000
Tanggal Update: 1234567890
==============================================================

Service                        Jumlah IP Ranges
--------------------------------------------------------------
AMAZON                                     5000
EC2                                        3000
S3                                         2000
...
```

### 2. Cari IP Ranges Berdasarkan Service

Menampilkan semua IP ranges untuk service tertentu:

```bash
python aws_services.py --list-service EC2
python aws_services.py --list-service S3
python aws_services.py --list-service CLOUDFRONT
```

### 3. Filter Berdasarkan Region

Menampilkan IP ranges untuk service di region tertentu:

```bash
python aws_services.py --list-service EC2 --region us-east-1
python aws_services.py --list-service S3 --region ap-southeast-1
```

### 4. Simpan IP ke File

Menyimpan hanya IP address (tanpa detail lain) ke file di folder `ips`:

```bash
python aws_services.py --list-service EC2 --file ec2_ips.txt
python aws_services.py --list-service S3 --region ap-southeast-1 --file s3_apse1.txt
```

File akan disimpan di:

- `ips/ec2_ips.txt`
- `ips/s3_apse1.txt`

File output akan berisi:

```
3.5.140.0/22
13.34.37.64/27
13.34.65.64/27
...
```

### 5. Simpan Semua Service ke File Terpisah

Menyimpan semua service ke file terpisah secara otomatis di folder `ips`:

```bash
# Simpan semua service
python aws_services.py --save-all

# Simpan semua service di region tertentu
python aws_services.py --save-all --region us-east-1
```

Akan membuat file di folder `ips`:

- `ips/ec2_ips.txt`
- `ips/s3_ips.txt`
- `ips/cloudfront_ips.txt`
- `ips/dynamodb_ips.txt`
- dll.

Dengan region:

- `ips/ec2_us-east-1_ips.txt`
- `ips/s3_us-east-1_ips.txt`
- dll.

**Catatan:** Folder `ips` akan dibuat otomatis jika belum ada.

### 6. Cari Service Berdasarkan IP Address

Mencari service mana yang memiliki IP address tertentu:

```bash
python aws_services.py --filter-ip 52.95.245.0
python aws_services.py --filter-ip 3.5.140.0
```

Output:

```
Mencari IP: 52.95.245.0

✓ Ditemukan!
  Service: S3
  IP Prefix: 52.95.245.0/24
  Region: us-east-1
  Network Border Group: us-east-1
```

## Opsi Command Line

| Opsi             | Deskripsi                             | Contoh                    |
| ---------------- | ------------------------------------- | ------------------------- |
| `--list-service` | Cari IP ranges berdasarkan service    | `--list-service EC2`      |
| `--filter-ip`    | Cari service berdasarkan IP address   | `--filter-ip 52.95.245.0` |
| `--region`       | Filter berdasarkan region             | `--region us-east-1`      |
| `--file`         | Simpan hasil ke file                  | `--file output.txt`       |
| `--save-all`     | Simpan semua service ke file terpisah | `--save-all`              |

## Contoh Use Case

### Whitelist IP AWS S3 di Firewall

```bash
python aws_services.py --list-service S3 --region ap-southeast-1 --file s3_whitelist.txt
```

### Export Semua IP CloudFront

```bash
python aws_services.py --list-service CLOUDFRONT --file cloudfront_all.txt
```

### Cek IP Milik Service Apa

```bash
python aws_services.py --filter-ip 13.34.37.64
```

### Backup Semua IP Ranges per Service

```bash
python aws_services.py --save-all
```

## Data Source

Data diambil dari: https://ip-ranges.amazonaws.com/ip-ranges.json

Data ini diupdate secara berkala oleh AWS.

## Service AWS yang Tersedia

Beberapa service yang umum:

- AMAZON (semua AWS)
- EC2
- S3
- CLOUDFRONT
- ROUTE53
- DYNAMODB
- API_GATEWAY
- CLOUDFRONT_ORIGIN_FACING
- EC2_INSTANCE_CONNECT
- GLOBALACCELERATOR
- dan banyak lagi...

## Region AWS

Contoh region yang tersedia:

- `us-east-1` (N. Virginia)
- `us-west-2` (Oregon)
- `ap-southeast-1` (Singapore)
- `ap-southeast-3` (Jakarta)
- `eu-west-1` (Ireland)
- `GLOBAL` (untuk service global seperti CloudFront)

## Lisensi

Free to use.
