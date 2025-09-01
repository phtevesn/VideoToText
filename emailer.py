import smtplib

def send_email():
    sender_email = "notify.sin@gmail.com"
    receiver_email = "steveninouye@csus.edu"

    subject = "Slang Application"
    message = "whatever dakine you ran is pau"
    text = f"Subject: {subject} \n\n {message}"

    server = smtplib.SMTP("")
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()

    server.login(sender_email, "lzozmtgjihqyvxvk")

    server.sendmail(sender_email, receiver_email, text)

    server.quit()



