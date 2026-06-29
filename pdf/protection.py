import PyPDF2 # Virtual environment needed
import sys

# to run program in terminal:
# python3 protection.py "Document 3.pdf" Encrypted.pdf 1000 << 1 example

# protecting our document
def create_password_protected_pdf(input_pdf, output_pdf, password):
    try:
        # input_pdf is a file we want to encrypt, output_pdf is a file we will get, already encrypted/protected PDF file
        # opens the input PDF file in binary read mode
        with open(input_pdf, "rb") as pdf_file:
            # read and write our file
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            pdf_writer = PyPDF2.PdfWriter()

            # Iterate over all the pages in the input PDF
            for page_num in range(len(pdf_reader.pages)):
                # Add each page from the input PDF to the PDF writer
                pdf_writer.add_page(pdf_reader.pages[page_num])
            
            # encrypting the file
            pdf_writer.encrypt(password)

            # Write the encrypted PDF to the output file, so it will represent this encrypted file as output
            # opens the output PDF file in binary write mode
            with open(output_pdf, "wb") as output_file:
                # Write the output file
                pdf_writer.write(output_file)

            print(f"Password protected PDF saved as {output_pdf}")

    except FileNotFoundError:
        print(f"The file {input_pdf} was not found.")
    # catches any other exceptions that occur
    except Exception as e:
        print(f"Error: {e}")

# Defines the function that handles command-line arguments
def main():
    # Checking if the user makes a valid argument
    if len(sys.argv) != 4:
        print("Usage: python3 script.py input_pdf> <output_pdf> <password>")
        sys.exit(1)

    input_pdf = sys.argv[1] # argument 1
    output_pdf = sys.argv[2] # argument 2 
    password = sys.argv[3] # argument 3

    # calling the function that encrypts the PDF
    create_password_protected_pdf(input_pdf, output_pdf, password)

# top level code is run
if __name__ == "__main__":
    main()