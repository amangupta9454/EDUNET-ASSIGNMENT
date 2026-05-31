import os
import sys

def create_pdf(filename, title, content_list):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except ImportError:
        print(f"Error: reportlab is not installed. Cannot create {filename}.")
        return False
        
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    # Setup canvas
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Header Banner - Academic Navy Blue
    c.setFillColorRGB(0.05, 0.23, 0.40) # Deep Blue
    c.rect(0, height - 80, width, 80, fill=1, stroke=0)
    
    # Title Text in Banner
    c.setFillColorRGB(1.0, 1.0, 1.0) # White
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, height - 48, title)
    c.setFont("Helvetica", 10)
    c.drawString(40, height - 66, "CampusGuide AI - Official Document Archive (AY 2026 - 2027)")
    
    # Reset Fill color for body text
    c.setFillColorRGB(0.15, 0.15, 0.15)
    y = height - 120
    
    for item in content_list:
        if y < 60:
            c.showPage()
            # Mini-header for new page
            c.setFillColorRGB(0.05, 0.23, 0.40)
            c.rect(0, height - 40, width, 40, fill=1, stroke=0)
            c.setFillColorRGB(1.0, 1.0, 1.0)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(40, height - 25, f"{title} (Continued)")
            c.setFillColorRGB(0.15, 0.15, 0.15)
            y = height - 70
            
        if item.startswith("### "): # Heading
            y -= 15
            c.setFont("Helvetica-Bold", 12)
            c.drawString(40, y, item[4:])
            y -= 18
        elif item.startswith("- "): # Bullet point
            c.setFont("Helvetica", 10)
            text = item[2:]
            words = text.split(" ")
            lines = []
            current_line = "- "
            for word in words:
                if c.stringWidth(current_line + word, "Helvetica", 10) < (width - 80):
                    current_line += word + " "
                else:
                    lines.append(current_line)
                    current_line = "  " + word + " "
            lines.append(current_line)
            
            for line in lines:
                c.drawString(50, y, line)
                y -= 14
                if y < 60:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = height - 70
            y -= 4
        else: # Standard Paragraph
            c.setFont("Helvetica", 10)
            words = item.split(" ")
            lines = []
            current_line = ""
            for word in words:
                if c.stringWidth(current_line + word, "Helvetica", 10) < (width - 80):
                    current_line += word + " "
                else:
                    lines.append(current_line)
                    current_line = word + " "
            lines.append(current_line)
            
            for line in lines:
                c.drawString(40, y, line)
                y -= 14
                if y < 60:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = height - 70
            y -= 8
            
    c.save()
    print(f"Generated PDF: {filename} ({os.path.getsize(filename)} bytes)")
    return True

def generate_all_pdfs(pdfs_dir):
    os.makedirs(pdfs_dir, exist_ok=True)
    
    # 1. Admission Brochure
    create_pdf(
        os.path.join(pdfs_dir, "admission_brochure.pdf"),
        "CampusGuide University - Official Admission Brochure",
        [
            "Welcome to CampusGuide University, a premier institution dedicated to academic excellence, innovation, and holistic development. This brochure outlines the general admission policy, courses offered, eligibility criteria, and critical registration deadlines for the Academic Year 2026-27.",
            "### Available Academic Programs",
            "- Bachelor of Technology (B.Tech) in Computer Science & Engineering (CSE) - A 4-year professional engineering program covering AI, Cloud Computing, and Software Engineering.",
            "- Bachelor of Computer Applications (BCA) - A 3-year professional undergraduate course focused on computer applications, web development, and database administration.",
            "- Master of Computer Applications (MCA) - A 2-year advanced postgraduate course preparing systems analysts and software architects.",
            "- Master of Business Administration (MBA) - A 2-year leadership-focused curriculum with specializations in Finance, Marketing, HR, and Business Analytics.",
            "### Course Eligibility Criteria",
            "- BCA Eligibility: Candidates must have passed 10+2 (Higher Secondary) or equivalent examination from a recognized board (CBSE, ISC, or State Boards) with at least 50% marks in aggregate. Additionally, Mathematics or Computer Science must be one of the core subjects in 10+2.",
            "- B.Tech CSE Eligibility: Candidates must have completed 10+2 with Physics, Chemistry, and Mathematics (PCM) as core subjects, obtaining an aggregate score of at least 60% from a recognized board. Qualification in the Campus Entrance Test (CET) or JEE Main is mandatory.",
            "- MCA Eligibility: Candidates must hold a BCA or a Bachelor's Degree in Computer Science or equivalent, or passed B.Sc/B.Com/B.A. with Mathematics at 10+2 level or at Graduation level, with a minimum of 50% aggregate marks.",
            "- MBA Eligibility: Candidates must possess a Bachelor's Degree of minimum 3 years duration in any discipline from a recognized university, with a minimum score of 50% in graduation. Valid scores in CAT, MAT, or GMAT are highly preferred.",
            "### Mandatory Documents for Admission Verification",
            "At the time of document verification and final counseling, candidates must submit self-attested copies of the following documents alongside original papers:",
            "- 1. Class 10th Marksheet and Passing Certificate (Proof of Age).",
            "- 2. Class 12th (Higher Secondary) Marksheet and Certificate.",
            "- 3. Graduation Marksheets (all semesters) and Degree Certificate (for PG applicants).",
            "- 4. Transfer Certificate (TC) and Migration Certificate from the last attended institution.",
            "- 5. Character Certificate from the Principal of the last attended school/college.",
            "- 6. Five (5) recent passport-sized color photographs against a white background.",
            "- 7. Government-issued photo identity proof (Aadhaar Card, Passport, or Voter ID).",
            "- 8. Valid Entrance Exam Scorecard (JEE/CET/CAT/MAT/GMAT) if applicable.",
            "### Last Date to Apply",
            "Please note the following deadline for submission of applications:",
            "- The last date to apply for admission to all undergraduate (UG) and postgraduate (PG) courses is July 31, 2026. No applications will be entertained after 11:59 PM on the final date. Classes are scheduled to commence in August.",
        ]
    )
    
    # 2. Fee Structure
    create_pdf(
        os.path.join(pdfs_dir, "fee_structure.pdf"),
        "CampusGuide University - Official Fee Structure",
        [
            "This document highlights the comprehensive fee schedules for various engineering, computer application, and management programs for the Academic Year 2026-27. All amounts are quoted in Indian Rupees (Rs.).",
            "### Program Tuition Fees",
            "- B.Tech CSE Fee: The annual tuition fee for the Bachelor of Technology (B.Tech) in Computer Science & Engineering (CSE) is Rs. 1,20,000 per annum. This is payable in two equal installments of Rs. 60,000 per semester.",
            "- BCA Fee: The annual tuition fee for the Bachelor of Computer Applications (BCA) is Rs. 60,000 per annum, payable in two semester installments of Rs. 30,000.",
            "- MCA Fee: The annual tuition fee for the Master of Computer Applications (MCA) is Rs. 80,000 per annum, payable in semester installments of Rs. 40,000.",
            "- MBA Fee: The annual tuition fee for the Master of Business Administration (MBA) is Rs. 1,50,000 per annum, payable in semester installments of Rs. 75,000.",
            "### Miscellaneous and Examination Fees",
            "- Registration Fee: A one-time non-refundable admission registration fee of Rs. 5,000 is payable by all newly admitted students at the time of locking their seats.",
            "- Security Deposit: A refundable caution money deposit of Rs. 10,000 is payable at admission, which will be returned upon completion of the course, subject to clearance.",
            "- Semester Examination Fee: An examination fee of Rs. 2,500 per semester is payable prior to the commencement of mid-term and end-term examinations.",
            "- Library and Lab Development Fee: An annual charges of Rs. 8,000 is applicable to engineering and computing courses to facilitate modern lab equipment access.",
            "### Late Payment Penalty",
            "All semester fees must be paid within 15 days of the start of the semester classes. A fine of Rs. 100 per day will be levied after the due date up to a maximum of 30 days, following which the student's registration may be provisionally suspended."
        ]
    )
    
    # 3. Scholarship Information
    create_pdf(
        os.path.join(pdfs_dir, "scholarship_information.pdf"),
        "CampusGuide University - Scholarship & Financial Aid Guide",
        [
            "CampusGuide University is committed to fostering academic talent and supporting students from diverse economic backgrounds. We offer a variety of merit-based and need-based scholarships for the Academic Year 2026-27.",
            "### Merit-Based Scholarships for Freshmen",
            "Freshmen entering undergraduate programs (B.Tech and BCA) are eligible for tuition fee waivers based on their class 12th board aggregate marks:",
            "- 100% Tuition Fee Waiver: Awarded to students scoring 95.0% and above in aggregate in Class 12th Board examinations.",
            "- 50% Tuition Fee Waiver: Awarded to students scoring between 90.0% and 94.9% in aggregate in Class 12th Board examinations.",
            "- 25% Tuition Fee Waiver: Awarded to students scoring between 80.0% and 89.9% in aggregate in Class 12th Board examinations.",
            "### Sports and Extra-Curricular Scholarship",
            "We value athletic excellence and offer scholarship support to active athletes:",
            "- National/International Players: A 100% waiver on tuition fees is awarded to candidates who have represented the country or played at the national level in recognized sports associations.",
            "- State-Level Players: A 50% tuition fee waiver is awarded to candidates with gold or silver medals at state-level sports championships.",
            "### Financial Need-Based Assistance",
            "Students whose annual family income from all sources is less than Rs. 3,000,000 can apply for need-based tuition waivers of up to 50%. A valid income certificate issued by a government authority (Tahsildar or equivalent) is required to claim this benefit.",
            "### Scholarship Renewal Criteria",
            "All scholarship benefits are awarded initially for the first year. To renew the scholarship in subsequent semesters, the student must maintain a minimum Cumulative Grade Point Average (CGPA) of 8.0 with no backlogs (F grades) and maintain 75% attendance in all courses."
        ]
    )
    
    # 4. Hostel Information
    create_pdf(
        os.path.join(pdfs_dir, "hostel_information.pdf"),
        "CampusGuide University - Hostel Accommodation Details",
        [
            "Safe, hygienic, and comfortable residential options are provided on-campus for both boys and girls. The university host five distinct hostels featuring round-the-clock power backup, hot water supplies, high-speed Wi-Fi, and 24/7 security services.",
            "### Hostel Accommodation Options & Fees",
            "The annual hostel fee structure for the academic year 2026-27 is outlined below. The fee is charged per academic year (10 months) and must be paid in full during the admission process:",
            "- Single Occupancy AC Room: Rs. 1,10,000 per academic year.",
            "- Double Occupancy Non-AC Room: Rs. 75,000 per academic year.",
            "- Triple Occupancy Non-AC Room: Rs. 60,000 per academic year.",
            "### Essential Inclusions in Hostel Fees",
            "All hostel boarding fees include the following facilities without any supplementary charges:",
            "- 1. Lodging in spacious rooms equipped with a study table, chair, wardrobe, and single bed.",
            "- 2. Standard Mess Charges: Four meals a day (Nutritious breakfast, lunch, high tea with snacks, and wholesome dinner). Vegetarian and egg-based meals are served daily, with non-vegetarian options served twice a week.",
            "- 3. 24/7 high-speed secure Wi-Fi throughout the residential zone.",
            "- 4. Complimentary laundry service twice a week.",
            "- 5. Free access to the campus indoor sports facility and gym.",
            "### Booking Policy",
            "Hostel seats are limited and allocated strictly on a first-come, first-served basis. Students who require accommodation are strongly advised to secure their rooms by submitting the hostel booking deposit of Rs. 10,000 alongside their course academic registration fee."
        ]
    )
    
    # 5. Academic Calendar
    create_pdf(
        os.path.join(pdfs_dir, "academic_calendar.pdf"),
        "CampusGuide University - Official Academic Calendar",
        [
            "The academic calendar schedules the important sessions, holidays, and examination blocks for undergraduate and postgraduate programs during the Fall Semester (August - December 2026).",
            "### Key Admission and Commencement Milestones",
            "- Last Date to Submit Academic Admission Fees: August 5, 2026.",
            "- Student Induction and Mandatory Orientation: August 10, 2026 to August 13, 2026.",
            "- Fall Semester Classes Commence: August 16, 2026.",
            "- Late Course Registration & Add/Drop Deadline: August 25, 2026.",
            "### Semester Examination Timeline",
            "- Mid-Term Examinations: October 12, 2026 to October 18, 2026.",
            "- Practical/Laboratory End-Term Examinations: December 1, 2026 to December 7, 2026.",
            "- Theory End-Term Examinations: December 10, 2026 to December 22, 2026.",
            "- Announcement of Final Semester Results: January 15, 2027.",
            "### Planned Vacations and Semester Breaks",
            "- Dussehra Break: October 22, 2026 to October 26, 2026.",
            "- Diwali Break: November 10, 2026 to November 14, 2026.",
            "- Winter Vacation: December 24, 2026 to January 10, 2027.",
            "- Commencement of Spring Semester 2027 Classes: January 12, 2027."
        ]
    )

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    target_dir = os.path.join(base_dir, "pdfs")
    print(f"Generating mock admission PDFs in: {target_dir}")
    
    # Ensure reportlab is available
    try:
        import reportlab
    except ImportError:
        print("ReportLab is not installed. Let's install dependencies first.")
        sys.exit(1)
        
    generate_all_pdfs(target_dir)
    print("All mock PDFs generated successfully.")
