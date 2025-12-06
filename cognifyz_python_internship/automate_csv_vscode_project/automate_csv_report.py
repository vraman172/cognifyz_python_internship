"""
Automate CSV Report Generator (Enhanced)

Saves as: automate_csv_report.py

Enhancements added:
- Email delivery of report (SMTP over TLS) with attachments (Excel report + optional PDF of charts)
- Option to combine saved charts into a single PDF using matplotlib.backends.backend_pdf.PdfPages
- Optional date parsing for specified columns
- CLI flags for email settings, PDF creation, and basic transformations
- Prints suggested cron / Task Scheduler examples after successful run

Requirements:
- Python 3.8+
- pandas
- openpyxl
- matplotlib

Install requirements:
    pip install pandas openpyxl matplotlib

Usage example:
    python automate_csv_report.py --input_dir ./data --output_dir ./reports --archive_dir ./archive \
        --email_to you@example.com --email_from me@example.com --smtp_server smtp.example.com --smtp_port 587 --smtp_user me@example.com

"""

import argparse
import os
import sys
import glob
import shutil
from datetime import datetime
import logging
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

def setup_logging(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    log_file = os.path.join(output_dir, "automation.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    logging.info("Logging initialized. Log file: %s", log_file)

def find_csv_files(input_dir, pattern="*.csv", recursive=False):
    if recursive:
        pattern_path = os.path.join(input_dir, "**", pattern)
        files = glob.glob(pattern_path, recursive=True)
    else:
        pattern_path = os.path.join(input_dir, pattern)
        files = glob.glob(pattern_path)
    files = sorted([f for f in files if os.path.isfile(f)])
    logging.info("Found %d file(s) matching pattern %s", len(files), pattern_path)
    return files

def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]
    return df

def load_and_concat(files, parse_date_cols=None):
    frames = []
    for f in files:
        try:
            if parse_date_cols:
                df = pd.read_csv(f, parse_dates=parse_date_cols)
            else:
                df = pd.read_csv(f)
            df = normalize_columns(df)
            df['source_file'] = os.path.basename(f)
            frames.append(df)
            logging.info("Loaded %s with shape %s", f, df.shape)
        except Exception as e:
            logging.exception("Failed to read %s: %s", f, e)
    if not frames:
        return pd.DataFrame()
    combined = pd.concat(frames, ignore_index=True, sort=False)
    logging.info("Concatenated DataFrame shape: %s", combined.shape)
    return combined

def numeric_summary(df):
    if df.empty:
        return pd.DataFrame()
    num = df.select_dtypes(include=['number'])
    if num.empty:
        logging.info("No numeric columns found for summary.")
        return pd.DataFrame()
    summary = pd.DataFrame({
        'count': num.count(),
        'mean': num.mean(),
        'median': num.median(),
        'std': num.std(),
        'min': num.min(),
        'max': num.max()
    })
    summary = summary.round(4)
    logging.info("Computed numeric summary for %d numeric columns.", num.shape[1])
    return summary

def save_report(combined_df, summary_df, output_dir, report_name_prefix="report", make_pdf=False):
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_path = os.path.join(output_dir, f"{report_name_prefix}_{timestamp}.xlsx")

    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        combined_df.to_excel(writer, sheet_name='Raw_Data', index=False)
        if not summary_df.empty:
            summary_df.to_excel(writer, sheet_name='Summary')
    logging.info("Saved Excel report: %s", excel_path)

    # Save simple charts for up to top 8 numeric columns
    num_cols = combined_df.select_dtypes(include=['number']).columns.tolist()
    chart_paths = []
    for col in num_cols[:8]:
        plt.figure()
        combined_df[col].dropna().plot(kind='hist', bins=30)
        plt.title(f"Distribution of {col}")
        plt.xlabel(col)
        plt.ylabel('frequency')
        chart_path = os.path.join(output_dir, f"{report_name_prefix}_{col}_{timestamp}.png")
        plt.savefig(chart_path, bbox_inches='tight')
        plt.close()
        chart_paths.append(chart_path)
        logging.info("Saved chart: %s", chart_path)

    pdf_path = None
    if make_pdf and chart_paths:
        pdf_path = os.path.join(output_dir, f"{report_name_prefix}_charts_{timestamp}.pdf")
        try:
            with PdfPages(pdf_path) as pdf:
                for img in chart_paths:
                    fig = plt.figure()
                    arr = plt.imread(img)
                    plt.axis('off')
                    plt.imshow(arr)
                    pdf.savefig(fig, bbox_inches='tight')
                    plt.close()
            logging.info("Saved combined PDF of charts: %s", pdf_path)
        except Exception as e:
            logging.exception("Failed to create PDF: %s", e)
            pdf_path = None

    return excel_path, chart_paths, pdf_path

def archive_files(files, archive_dir):
    if not files:
        logging.info("No files to archive.")
        return
    os.makedirs(archive_dir, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    for f in files:
        try:
            base = os.path.basename(f)
            dest = os.path.join(archive_dir, f"{ts}__{base}")
            shutil.move(f, dest)
            logging.info("Archived %s -> %s", f, dest)
        except Exception as e:
            logging.exception("Failed to archive %s: %s", f, e)

def send_email(smtp_server, smtp_port, smtp_user, smtp_password, email_from, email_to, subject, body, attachments=None):
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = email_from
        msg['To'] = email_to
        msg.set_content(body)

        # Attach files
        attachments = attachments or []
        for path in attachments:
            try:
                with open(path, 'rb') as f:
                    data = f.read()
                maintype = 'application'
                subtype = 'octet-stream'
                filename = os.path.basename(path)
                msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filename)
                logging.info("Attached file to email: %s", path)
            except Exception as e:
                logging.exception("Failed to attach %s: %s", path, e)

        # Send via SMTP
        with smtplib.SMTP(smtp_server, smtp_port, timeout=30) as server:
            server.ehlo()
            if smtp_port == 587:
                server.starttls()
                server.ehlo()
            if smtp_user and smtp_password:
                server.login(smtp_user, smtp_password)
            server.send_message(msg)
        logging.info("Email sent to %s", email_to)
        return True
    except Exception as e:
        logging.exception("Failed to send email: %s", e)
        return False

def parse_args():
    parser = argparse.ArgumentParser(description="Automate CSV report generation (enhanced)")
    parser.add_argument('--input_dir', required=True, help='Directory containing CSV files')
    parser.add_argument('--output_dir', required=True, help='Directory to save reports and charts')
    parser.add_argument('--archive_dir', required=False, help='Directory to move processed CSVs')
    parser.add_argument('--pattern', default='*.csv', help='File glob pattern (default: *.csv)')
    parser.add_argument('--recursive', action='store_true', help='Search directories recursively')
    parser.add_argument('--keep_files', action='store_true', help="Don't move processed files to archive (if set, won't archive)")
    parser.add_argument('--report_prefix', default='report', help='Prefix for report files')
    parser.add_argument('--make_pdf', action='store_true', help='Combine charts into a single PDF and attach to email')
    parser.add_argument('--parse_dates', nargs='+', help='Column names to parse as dates (case-insensitive)')

    # Email options
    parser.add_argument('--email_to', help='Recipient email address')
    parser.add_argument('--email_from', help='From email address')
    parser.add_argument('--smtp_server', help='SMTP server host (e.g. smtp.gmail.com)')
    parser.add_argument('--smtp_port', type=int, default=587, help='SMTP port (default: 587)')
    parser.add_argument('--smtp_user', help='SMTP username (if required)')
    parser.add_argument('--smtp_password', help='SMTP password or app password (if required)')

    return parser.parse_args()

def suggest_scheduling_examples():
    cron_example = "0 9 * * 1 /usr/bin/python3 /path/to/automate_csv_report.py --input_dir /data --output_dir /reports --archive_dir /archive --smtp_user you@example.com --smtp_password 'APP-PASS' --email_to you@example.com"
    task_scheduler = "schtasks /Create /SC DAILY /TN \\\"CSV_Report\\\" /TR \\\"python C:\\\\path\\\\to\\\\automate_csv_report.py --input_dir C:\\\\data --output_dir C:\\\\reports --archive_dir C:\\\\archive --email_to you@example.com\\\" /ST 09:00"
    return cron_example, task_scheduler

def main():
    args = parse_args()
    setup_logging(args.output_dir)

    files = find_csv_files(args.input_dir, pattern=args.pattern, recursive=args.recursive)
    if not files:
        logging.warning("No input files found. Exiting.")
        return

    # Normalize date column names to lowercase underscored for parsing
    parse_date_cols = None
    if args.parse_dates:
        parse_date_cols = [c.strip() for c in args.parse_dates]

    combined = load_and_concat(files, parse_date_cols)
    if combined.empty:
        logging.warning("Combined DataFrame is empty after loading files. Exiting.")
        return

    summary = numeric_summary(combined)

    excel_path, charts, pdf_path = save_report(combined, summary, args.output_dir, report_name_prefix=args.report_prefix, make_pdf=args.make_pdf)

    if args.archive_dir and not args.keep_files:
        archive_files(files, args.archive_dir)
    else:
        logging.info("Skipping archiving (archive_dir not set or --keep_files used).")

    # Email if requested
    if args.email_to and args.email_from and args.smtp_server:
        attachments = [excel_path]
        if args.make_pdf and pdf_path:
            attachments.append(pdf_path)
        sent = send_email(
            smtp_server=args.smtp_server,
            smtp_port=args.smtp_port,
            smtp_user=args.smtp_user,
            smtp_password=args.smtp_password,
            email_from=args.email_from,
            email_to=args.email_to,
            subject=f"Automated CSV Report: {os.path.basename(excel_path)}",
            body=f"Please find attached the automated report generated on {datetime.now().isoformat()}",
            attachments=attachments
        )
        if not sent:
            logging.error("Email requested but failed to send.")
    else:
        logging.info("Email not requested or missing SMTP/from/to settings.")

    cron_example, task_scheduler = suggest_scheduling_examples()
    logging.info("Suggested cron example: %s", cron_example)
    logging.info("Suggested Windows Task Scheduler example: %s", task_scheduler)

    logging.info("Done. Report: %s", excel_path)


if __name__ == '__main__':
    main()
