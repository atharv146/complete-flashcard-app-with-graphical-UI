import sys
import json
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QScrollArea,
    QInputDialog, QMessageBox, QHBoxLayout, QGridLayout, QDialog
)
from PyQt5.QtCore import Qt, QPropertyAnimation, QRect


# Function to save flashcards to a JSON file
def save_flashcard(front_text, back_text):
    flashcard = {"front": front_text, "back": back_text}
    try:
        with open("flashcards.json", "r+") as file:
            data = json.load(file)
            data.append(flashcard)
            file.seek(0)
            json.dump(data, file, indent=4)
    except FileNotFoundError:
        with open("flashcards.json", "w") as file:
            json.dump([flashcard], file, indent=4)


# Function to load flashcards from a JSON file
def load_flashcards():
    try:
        with open("flashcards.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


# Function to save updated flashcards after deletion
def save_all_flashcards(flashcards):
    with open("flashcards.json", "w") as file:
        json.dump(flashcards, file, indent=4)


# Helper function to style QInputDialog
def style_input_dialog(dialog):
    dialog.setStyleSheet("background-color: black; color: white;")
    dialog.resize(300, 150)


class FlashcardWidget(QWidget):
    def __init__(self, front_text, back_text, index):
        super().__init__()
        self.front_text = "Front: " + front_text
        self.back_text = "Back: " + back_text
        self.index = index
        self.is_flipped = False

        # Set fixed size and style
        self.setFixedSize(250, 200)  # Adjust the size as needed
        self.setStyleSheet(
            "background-color: yellow; border-radius: 15px; border: 2px solid black;"
        )

        # Label for text
        self.label = QLabel(self.front_text, self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("color: black; font-size: 16px;")
        self.label.setWordWrap(True)

        # Layout
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        self.setLayout(layout)

    def mousePressEvent(self, event):
        if not self.is_flipped:
            self.label.setText(self.back_text)
        else:
            self.label.setText(self.front_text)
        self.is_flipped = not self.is_flipped


# Screen to view flashcards
class ViewFlashcardsScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("View Flashcards")
        self.setStyleSheet("background-color: #1E1E2F;")

        # Scrollable area
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)

        # Container for flashcards
        container = QWidget()
        scroll.setWidget(container)

        # Main layout for scroll area
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)

        # Create a layout for the flashcards (horizontal layout)
        layout = QVBoxLayout(container)  # Main layout for the container
        row_layout = QHBoxLayout()  # Layout for each row of flashcards
        layout.addLayout(row_layout)

        # Load flashcards
        flashcards = load_flashcards()
        for index, card in enumerate(flashcards):
            flashcard_widget = FlashcardWidget(card["front"], card["back"], index + 1)

            # Add flashcard widget to the row layout
            row_layout.addWidget(flashcard_widget)

            # Check if we should move to the next row
            if (index + 1) % 7 == 0:  # Adjust this number for the desired number of cards per row
                row_layout = QHBoxLayout()  # Start a new row layout
                layout.addLayout(row_layout)

        exit_button = QPushButton("Exit")
        exit_button.setStyleSheet("background-color: yellow; font-size: 16px; padding: 20px; border-radius: 10px; color: black;")
        exit_button.clicked.connect(self.close)
        main_layout.addWidget(exit_button, alignment=Qt.AlignCenter)

        # Set layout for the main window
        self.setLayout(main_layout)


# Quiz mode screen
class QuizModeScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Quiz Mode")
        self.setStyleSheet("background-color: #1E1E2F;")
        self.flashcards = load_flashcards()
        self.score = 0
        self.current_index = 0
        self.init_ui()
        

    def init_ui(self):
        layout = QVBoxLayout(self)

        if not self.flashcards:
            label = QLabel("No flashcards available for quiz.")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("color: white; font-size: 16px;")
            layout.addWidget(label)
        else:
            self.flashcard_widget = FlashcardWidget(
                self.flashcards[self.current_index]["front"], self.flashcards[self.current_index]["back"], self.current_index+1
            )
            layout.addWidget(self.flashcard_widget)

            navigation_layout = QHBoxLayout()

            self.prev_button = QPushButton("< Previous")
            self.next_button = QPushButton("Next >")

            self.prev_button.setStyleSheet(
                "background-color: yellow; font-size: 16px; padding: 10px; border-radius: 10px; color:black"
            )

            self.next_button.setStyleSheet(
                "background-color: yellow; font-size: 16px; padding: 10px; border-radius: 10px; color:black"
            )

            self.prev_button.clicked.connect(self.prev_flashcard)
            self.next_button.clicked.connect(self.next_flashcard)

            navigation_layout.addWidget(self.prev_button)
            navigation_layout.addWidget(self.next_button)

            layout.addLayout(navigation_layout)

            self.answer_button = QPushButton("Enter Answer")
            self.answer_button.setStyleSheet(
                "background-color: yellow; font-size: 16px; padding: 10px; border-radius: 10px; color:black"
            )
            self.answer_button.clicked.connect(self.check_answer)
            layout.addWidget(self.answer_button)



            exit_button = QPushButton("Exit")
            exit_button.setStyleSheet(
                "background-color: yellow; font-size: 16px; padding: 10px; border-radius: 10px; color: black; min-width: 230px;"
            )
            exit_button.clicked.connect(self.close)
            layout.addWidget(exit_button, alignment=Qt.AlignCenter)


        self.setLayout(layout)

    def prev_flashcard(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.update_flashcard()

    def next_flashcard(self):
        if self.current_index < len(self.flashcards) - 1:
            self.current_index += 1
            self.update_flashcard()

    def update_flashcard(self):
        card = self.flashcards[self.current_index]
        self.flashcard_widget.front_text = card["front"]
        self.flashcard_widget.back_text = card["back"]
        self.flashcard_widget.label.setText(card["front"])
        self.flashcard_widget.is_flipped = False

    def check_answer(self):
        dialog = QInputDialog(self)
        dialog.setWindowTitle("Your Answer")
        dialog.setLabelText("Enter your answer:")
        style_input_dialog(dialog)
        if dialog.exec() == QDialog.Accepted:
            user_answer = dialog.textValue().strip()
            correct_answer = self.flashcards[self.current_index]["back"]
            if user_answer.lower() == correct_answer.strip().lower():
                self.score += 1
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle("Correct!")
                msg_box.setText(f"Correct! Your score: {self.score}")
                msg_box.setStyleSheet("background-color: black; color: white;")
                msg_box.exec_()
            else:
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle("Incorrect")
                msg_box.setText(f"Correct answer: {correct_answer}")
                msg_box.setStyleSheet("background-color: black; color: white;")
                msg_box.exec_()

# Main flashcard app
class FlashcardApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Flashcard App")
        self.showFullScreen()
        self.setStyleSheet("background-color: #1E1E2F;")

        layout = QVBoxLayout(self)

        # Title label
        title_label = QLabel("Flashcard App")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: white; font-size: 32px; font-weight: bold;")
        layout.addWidget(title_label)

        # Grid layout for buttons
        button_layout = QGridLayout()

        # Buttons for actions
        create_button = QPushButton("Create Flashcard")
        view_button = QPushButton("View Flashcards")
        delete_button = QPushButton("Delete Flashcards")
        quiz_button = QPushButton("Quiz Mode")
        exit_button = QPushButton("Exit")

        buttons = [create_button, view_button, delete_button, quiz_button, exit_button]
        for button in buttons:
            button.setStyleSheet(
                "background-color: yellow; font-size: 16px; padding: 10px; border-radius: 10px;"
            )
            button.setFixedSize(150, 50)

        button_layout.addWidget(create_button, 0, 0)
        button_layout.addWidget(view_button, 0, 1)
        button_layout.addWidget(delete_button, 1, 0)
        button_layout.addWidget(quiz_button, 1, 1)
        button_layout.addWidget(exit_button, 2, 0, 1, 2)

        layout.addLayout(button_layout)

        create_button.clicked.connect(self.create_flashcard)
        view_button.clicked.connect(self.view_flashcards_screen)
        delete_button.clicked.connect(self.delete_flashcards)
        quiz_button.clicked.connect(self.start_quiz_mode)
        exit_button.clicked.connect(self.close)

        self.setLayout(layout)

    def create_flashcard(self):
        # Create and customize the dialog for the front text
        front_dialog = QInputDialog(self)
        front_dialog.setWindowTitle("Create Flashcard")
        front_dialog.setLabelText("Enter the front text:")
        style_input_dialog(front_dialog)
    
        if front_dialog.exec() == QDialog.Accepted:
            front_text = front_dialog.textValue().strip()  # Get and clean the entered text

            if front_text:  # Proceed only if the front text is not empty
                # Create and customize the dialog for the back text
                back_dialog = QInputDialog(self)
                back_dialog.setWindowTitle("Create Flashcard")
                back_dialog.setLabelText("Enter the back text:")
                style_input_dialog(back_dialog)
            
                if back_dialog.exec() == QDialog.Accepted:
                    back_text = back_dialog.textValue().strip()  # Get and clean the entered text

                    if back_text:  # Proceed only if the back text is not empty
                        # Save the flashcard data as a JSON object
                        save_flashcard(front_text, back_text)

                        # Confirmation message
                        msg = QMessageBox(self)
                        msg.setWindowTitle("Flashcard Created")
                        msg.setText("Flashcard saved successfully!")
                        msg.setStyleSheet("background-color: black; color: white;")
                        msg.exec_()

    def view_flashcards_screen(self):
        self.view_screen = ViewFlashcardsScreen()
        self.view_screen.showFullScreen()
        self.view_screen.show()

    def delete_flashcards(self):
        # Load flashcards
        flashcards = load_flashcards()
        if not flashcards:
            msg = QMessageBox(self)
            msg.setWindowTitle("No Flashcards")
            msg.setText("No flashcards to delete.")
            msg.setStyleSheet("color:white;background-color:black")
            msg.exec_()
            return

        # Create a list of flashcards for selection
        items = [f"{card['front']} - {card['back']}" for card in flashcards]

        # Create a custom QInputDialog for selecting a flashcard
        dialog = QInputDialog(self)
        dialog.setWindowTitle("Delete Flashcard")
        dialog.setLabelText("Select a flashcard to delete:")
        dialog.setComboBoxItems(items)
        style_input_dialog(dialog)
        if dialog.exec() == QDialog.Accepted:
            selected_item = dialog.textValue()
            if selected_item:
                index = items.index(selected_item)
                del flashcards[index]
                save_all_flashcards(flashcards)

                msg = QMessageBox(self)
                msg.setWindowTitle("Flashcard Deleted")
                msg.setText("Flashcard deleted successfully.")
                msg.setStyleSheet("color:white;background-color:black")
                msg.exec_()

    def start_quiz_mode(self):
        self.quiz_screen = QuizModeScreen()
        self.quiz_screen.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)            
    window = FlashcardApp()
    window.show()
    sys.exit(app.exec_())