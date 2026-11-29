import os
import sys
import json
import ctypes
import webbrowser
from pathlib import Path
from PySide6.QtCore import Qt, QEvent, QRect
from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication, QMainWindow, QDialog, QLabel, QMessageBox, QStyleFactory, QMenu, QStatusBar
from PySide6.QtGui import QActionGroup, QPalette, QRegion
from PySide6.QtCore import QSettings, QByteArray, QSize, QPoint
from .ui.mainwindow import Ui_MainWindow # Make sure this path is correct
from PySide6.QtCore import QTimer
from PySide6.QtCore import QStandardPaths
from PySide6.QtGui import QFont, QColor
from .CalcOperations import CalcOperations
from .TrigMode import TrigMode
from PySide6.QtCore import QUrl
from .ui.ClickableLabelStyle import ClickableLabelStyle
from .AboutDialog import AboutDialog
from .NumFormatDialog import NumFormatDialog
from .NumericFormat import NumericFormat
from .CellValue import CellValue
from .AppGlobals import AppGlobals
from .UiGlobals import UiGlobals
from .NumericCellValue import NumericCellValue
from PySide6.QtCore import QLocale, QDate, QTime
from .OptionsDialog import OptionsDialog
from .settings_dialog import SettingsDialog
from .CommentDialog import CommentDialog
from .CommentCellValue import CommentCellValue
from .key_preselect import KeyPreselect
from .WordSize import WordSize
from .NumberBase import NumberBase
from .IntegerCellValue import IntegerCellValue
from .ui.NumberBaseLabel import NumberBaseLabel
from .CalcMode import CalcMode
from .ComplexNumberForm import ComplexNumberForm
from .ShiftRotateOperation import ShiftRotateOperation
from .days_in_year import DaysInYear
from .payment_period import PaymentPeriod

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        AppGlobals.locale = QLocale(QLocale.C)  # Set the locale to C (English)
        self.initialized = False # Flag for only one time operations in showevent, e. g. date_time_stamp
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.trig_mode_group = QActionGroup(self)
        self.trig_mode_group.setExclusive(True)
        self.trig_mode_group.addAction(self.ui.action_DEG)
        self.trig_mode_group.addAction(self.ui.action_RAD)
        self.trig_mode_group.addAction(self.ui.action_GRA)

        self.calc_mode_group = QActionGroup(self)
        self.calc_mode_group.setExclusive(True)
        self.calc_mode_group.addAction(self.ui.actionScientificMode)
        self.calc_mode_group.addAction(self.ui.actionBaseNMode)
        self.calc_mode_group.addAction(self.ui.actionComplexNumbersMode)

        self.complex_number_form_group = QActionGroup(self)
        self.complex_number_form_group.setExclusive(True)
        self.complex_number_form_group.addAction(self.ui.actionRectangularForm)
        self.complex_number_form_group.addAction(self.ui.actionPolarForm)

        self.word_size_group = QActionGroup(self)
        self.word_size_group.setExclusive(True)
        self.word_size_group.addAction(self.ui.actionByte)
        self.word_size_group.addAction(self.ui.actionWord)
        self.word_size_group.addAction(self.ui.actionDWord)
        self.word_size_group.addAction(self.ui.actionQWord)

        self.number_base_group = QActionGroup(self)
        self.number_base_group.setExclusive(True)
        self.number_base_group.addAction(self.ui.actionDecimal)
        self.number_base_group.addAction(self.ui.actionBinary)
        self.number_base_group.addAction(self.ui.actionOctal)
        self.number_base_group.addAction(self.ui.actionHexadecimal)

        self.bitwise_shift_group = QActionGroup(self)
        self.bitwise_shift_group.setExclusive(True)
        self.bitwise_shift_group.addAction(self.ui.actionArithmeticShift)
        self.bitwise_shift_group.addAction(self.ui.actionLogicalShift)
        self.bitwise_shift_group.addAction(self.ui.actionCircularShift)
        self.bitwise_shift_group.addAction(self.ui.actionCircularShiftCarry)

        # prepare for scientific mode
        self.ui.baseNscrollArea.hide()
        self.ui.plusLabel.hide()
        self.ui.inputImagTextEdit.hide()
        self.ui.iLabel.hide()        

        # background color of C and AC buttons
        self.c_ac_bg_color = QColor("#EAEAFF")
        self.second_function_bg_color = QColor("#ECFAFC")
        self.button_orig_bg_color = None
        self.arithmetic_operation_color = QColor("#FAFAFA")
        self.number_key_color = QColor("#FFFFFF")
        self.home_row_color = QColor("#D6E4FF")

        AppGlobals.input_box = self.ui.inputTextEdit
        AppGlobals.input_imag_box = self.ui.inputImagTextEdit
        AppGlobals.expressionLabel = self.ui.expressionLabel

        AppGlobals.history = self.ui.historyTextBrowser
        AppGlobals.history.anchorClicked.connect(AppGlobals.input_box.history_link_clicked)
        # Disable automatic link handling (prevents "No document for..." error)
        AppGlobals.history.setOpenExternalLinks(False)
        AppGlobals.history.setOpenLinks(False)

        self.ui.action_DEG.triggered.connect(self.mode_deg)
        self.ui.action_RAD.triggered.connect(self.mode_rad)
        self.ui.action_GRA.triggered.connect(self.mode_gra)
        self.ui.action_convert_to_deg.triggered.connect(self.convert_to_deg)
        self.ui.action_convert_to_rad.triggered.connect(self.convert_to_rad)
        self.ui.action_convert_to_gra.triggered.connect(self.convert_to_gra)

        self.ui.actionScientificMode.triggered.connect(self.set_scientific_mode)
        self.ui.actionBaseNMode.triggered.connect(self.set_base_n_mode)
        self.ui.actionComplexNumbersMode.triggered.connect(self.set_complex_numbers_mode)
        self.ui.actionRectangularForm.triggered.connect(self.set_rectangular_form_complex_number)
        self.ui.actionPolarForm.triggered.connect(self.set_polar_form_complex_number)

        self.ui.actionDecimal.triggered.connect(self.set_number_base_decimal)
        self.ui.actionBinary.triggered.connect(self.set_number_base_binary)
        self.ui.actionOctal.triggered.connect(self.set_number_base_octal)
        self.ui.actionHexadecimal.triggered.connect(self.set_number_base_hexadecimal)

        self.ui.actionByte.triggered.connect(self.set_word_size_byte)
        self.ui.actionWord.triggered.connect(self.set_word_size_word)
        self.ui.actionDWord.triggered.connect(self.set_word_size_dword)
        self.ui.actionQWord.triggered.connect(self.set_word_size_qword)

        self.ui.actionArithmeticShift.triggered.connect(self.set_bitwise_shift_arithmetic)
        self.ui.actionLogicalShift.triggered.connect(self.set_bitwise_shift_logical)
        self.ui.actionCircularShift.triggered.connect(self.set_bitwise_shift_circular)
        self.ui.actionCircularShiftCarry.triggered.connect(self.set_bitwise_shift_circular_carry)
        self.ui.actionToggleCarryFlag.triggered.connect(self.toggle_carry_flag)
        self.ui.actionSigned.triggered.connect(self.toggle_base_n_signed)

        self.ui.action_convert_from_binary.triggered.connect(self.convert_from_binary)
        self.ui.action_convert_from_octal.triggered.connect(self.convert_from_octal)
        self.ui.action_convert_from_decimal.triggered.connect(self.convert_from_decimal)
        self.ui.action_convert_from_hexadecimal.triggered.connect(self.convert_from_hexadecimal)
        self.ui.action_unit_conversion.triggered.connect(self.unit_conversion)

        self.ui.action_dms_to_dd.triggered.connect(self.dms_to_dd)

        self.ui.action_About.triggered.connect(self.show_about_dialog)
        self.ui.action_Help.triggered.connect(self.show_help)
        self.ui.action_numeric_format.triggered.connect(self.numeric_format)

        self.ui.actionInsertDateTime.triggered.connect(self.date_time_stamp)

        self.ui.action_arsinh.triggered.connect(self.arsinh)
        self.ui.action_arcosh.triggered.connect(self.arcosh)
        self.ui.action_artanh.triggered.connect(self.artanh)

        self.ui.action_ratio_c.triggered.connect(self.ratio_c)
        self.ui.action_ratio_d.triggered.connect(self.ratio_d)
        self.ui.action_linear_from_two_points.triggered.connect(self.linear_from_two_points)
        self.ui.action_calculate_y_from_linear.triggered.connect(self.calculate_y_from_linear)
        self.ui.action_phy_const.triggered.connect(AppGlobals.input_box.exec_phy_const)
        self.ui.action_options.triggered.connect(self.options)
        self.ui.actionToolsSettings.triggered.connect(self.tools_settings)
        self.ui.action_quadratic_equation.triggered.connect(self.quadratic_equation)
        self.ui.action_linear_system_two_equations.triggered.connect(self.linear_system_two_equations)

        self.ui.action_AWG_to_mm2.triggered.connect(self.awg_to_mm2)
        self.ui.action_mm2_to_AWG.triggered.connect(self.mm2_to_awg)

        self.ui.actionSimpleInterest.triggered.connect(self.simple_interest)
        self.ui.actionCompoundInterest.triggered.connect(self.compound_interest)
        self.ui.actionAmortization.triggered.connect(self.amortization)

        # Define a list to store QPushButton objects
        self.button_list = []
        self.leftside_button_list = [] # for arrange position and size
        self.numpad_button_list = [] # for arrange position and size

        self.ui.pushButtonSpace.row = 4
        self.ui.pushButtonSpace.column = 2
        self.ui.pushButtonSpace.bg_color = self.arithmetic_operation_color

        if AppGlobals.right_side_keyboard_visible:
            self.ui.pushButtonSpace.norm_width = 8.93
        else:
            self.ui.pushButtonSpace.norm_width = 3.95

        self.font_long_names = QFont("Helvetica", 9)
        
        self.ui.pushButtonSpace.setText("Comment")
        self.ui.pushButtonSpace.shift_text = "MC"
        self.ui.pushButtonSpace.ctrl_text = "MC"
        self.ui.pushButtonSpace.base_operation = CalcOperations.comment
        self.ui.pushButtonSpace.shift_operation = CalcOperations.MC
        self.ui.pushButtonSpace.ctrl_operation = CalcOperations.MC
        UiGlobals.pushButtonSpace = self.ui.pushButtonSpace
        self.leftside_button_list.append(self.ui.pushButtonSpace)

        # the button is not used, candidate to remove from code
        self.ui.pushButtonLeftCtrlShift.row = 4
        self.ui.pushButtonLeftCtrlShift.column = 0
        self.ui.pushButtonLeftCtrlShift.norm_width = 1.5
        self.ui.pushButtonLeftCtrlShift.bg_color = self.c_ac_bg_color
        self.ui.pushButtonLeftCtrlShift.base_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonLeftCtrlShift.shift_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonLeftCtrlShift.ctrl_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonLeftCtrlShift.ctrl_shift_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonLeftCtrlShift.hide()
        self.leftside_button_list.append(self.ui.pushButtonLeftCtrlShift)

        # the button is not used, candidate to remove from code
        self.ui.pushButtonRightCtrlShift.row = 4
        self.ui.pushButtonRightCtrlShift.column = 5.5
        self.ui.pushButtonRightCtrlShift.norm_width = 1.5
        self.ui.pushButtonRightCtrlShift.bg_color = self.c_ac_bg_color
        self.ui.pushButtonRightCtrlShift.base_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonRightCtrlShift.shift_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonRightCtrlShift.ctrl_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonRightCtrlShift.ctrl_shift_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonRightCtrlShift.hide()
        self.leftside_button_list.append(self.ui.pushButtonRightCtrlShift)

        self.init_keyboard()
        self.arrange_keyboard()
        self.map_to_preselect()
        self.ui.buttonsFrame.setFixedHeight(5 * AppGlobals.keyboard_grid_height)   

        self.ui.calcModeLabel.setFixedSize(self.ui.pushButtonQ.x() - self.ui.pushButton1.x(),
            self.ui.pushButtonSpace.y() - self.ui.pushButton1.y())
        self.ui.calcModeLabel.move(self.ui.pushButton1.x() - 2, self.ui.pushButton1.y() + self.ui.pushButton1.height())
        self.ui.calcModeLabel.clicked.connect(self.calc_mode_label_clicked)

        AppGlobals.input_box.button_list = self.button_list
        AppGlobals.input_imag_box.button_list = AppGlobals.input_box.button_list

        #Preselect polling timer
        self.key_preselect = KeyPreselect(self.map_preselect)
        self.preselect_timer = QTimer()
        self.preselect_timer.timeout.connect(self.poll_key_preselect)
        self.preselect_timer.start(50)

        self.connect_table_signals()

        self.trig_mode_label = ClickableLabelStyle("TM")
        self.trig_mode_label.clicked.connect(self.trig_mode_label_clicked)
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.trig_mode_label)

        self.memory_label = ClickableLabelStyle(AppGlobals.memory_status_bar_text)
        self.memory_label.clicked.connect(self.memory_label_clicked)
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.memory_label)

        self.numeric_format_label = ClickableLabelStyle("Format:")
        self.numeric_format_label.clicked.connect(self.numeric_format_clicked)
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.numeric_format_label)

        self.number_base_label = NumberBaseLabel("Base:")
        self.number_base_label.clicked.connect(self.number_base_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.number_base_label)

        self.word_size_label = ClickableLabelStyle("WS:")
        self.word_size_label.clicked.connect(self.word_size_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.word_size_label)

        self.base_n_signed_label = ClickableLabelStyle("Sign")
        self.base_n_signed_label.clicked.connect(self.toggle_base_n_signed)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.base_n_signed_label)

        self.bitwise_shift_label = ClickableLabelStyle("<<>>")
        self.bitwise_shift_label.clicked.connect(self.bitwise_shift_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.bitwise_shift_label)

        self.carry_flag_label = ClickableLabelStyle("CF:")
        self.carry_flag_label.clicked.connect(self.carry_flag_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.carry_flag_label)

        self.bin_label = ClickableLabelStyle("")
        self.bin_label.clicked.connect(self.bin_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.bin_label)
        self.oct_label = ClickableLabelStyle("")
        self.oct_label.clicked.connect(self.oct_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.oct_label)
        self.dec_label = ClickableLabelStyle("")
        self.dec_label.clicked.connect(self.dec_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.dec_label)
        self.hex_label = ClickableLabelStyle("")
        self.hex_label.clicked.connect(self.hex_label_clicked)
        self.ui.baseNscrollAreaWidgetContents.layout().addWidget(self.hex_label)

        self.ui.plusLabel.clicked.connect(self.complex_number_form_label_clicked)
        self.ui.iLabel.clicked.connect(self.complex_number_form_label_clicked)

        self.capslock_label = QLabel("-")
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.capslock_label)
        self.numlock_label = QLabel("-")
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.numlock_label)
        self.status_label_current_stylesheet = "font-size: 15px;"
        self.mode_label = QLabel("-")
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.mode_label)

        self.invalid_number_label = QLabel("-")
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.invalid_number_label)

        self.free_message_label = QLabel("")
        self.ui.scrollAreaWidgetContents.layout().addWidget(self.free_message_label)

        self.settings = QSettings("Kudaschov", "ViCalc")
        self.read_settings()
        self.update_keyboard()

        self.save_path = os.path.join(
        QStandardPaths.writableLocation(QStandardPaths.AppDataLocation), "vicalc.html")
        self.load_table_data()         

        self.start_key_state_monitor()     

        # --- Connect the custom signal from InputTextEdit ---
        AppGlobals.input_box.shiftStatusChanged.connect(self.updateButtonsForShift)
        AppGlobals.input_box.ctrlStatusChanged.connect(self.updateButtonsForCtrl)
        AppGlobals.input_box.physicalShiftStatusChanged.connect(self.updateButtonsForPhysicalShift)
        AppGlobals.input_box.shiftHold.connect(self.updateButtonsForShiftHold)
        AppGlobals.input_box.keyboard_changed.connect(self.update_keyboard)
        AppGlobals.input_imag_box.shiftStatusChanged.connect(self.updateButtonsForShift)
        AppGlobals.input_imag_box.ctrlStatusChanged.connect(self.updateButtonsForCtrl)
        AppGlobals.input_imag_box.physicalShiftStatusChanged.connect(self.updateButtonsForPhysicalShift)
        AppGlobals.input_imag_box.shiftHold.connect(self.updateButtonsForShiftHold)
        AppGlobals.input_imag_box.keyboard_changed.connect(self.update_keyboard)

        AppGlobals.input_box.focusIn.connect(self.input_box_focus_in)
        AppGlobals.input_imag_box.focusIn.connect(self.input_box_focus_in)
        AppGlobals.input_box.focusOut.connect(self.change_mode)
        AppGlobals.input_imag_box.focusOut.connect(self.change_mode)

        AppGlobals.input_box.memory_changed.connect(self.memory_changed)
        AppGlobals.input_box.statusbar_changed.connect(self.statusbar_changed)
        AppGlobals.input_box.statusbar_message.connect(self.statusbar_free_message)
        AppGlobals.input_box.trig_mode_changed.connect(self.trig_mode_changed_over_keys)
        AppGlobals.input_imag_box.memory_changed.connect(self.memory_changed)
        AppGlobals.input_imag_box.statusbar_changed.connect(self.statusbar_changed)
        AppGlobals.input_imag_box.statusbar_message.connect(self.statusbar_free_message)
        AppGlobals.input_imag_box.trig_mode_changed.connect(self.trig_mode_changed_over_keys)

        # --- End custom signal connection ---       

        # Exit-Menüaktion verbinden
        self.ui.actionExit.triggered.connect(self.close)     
        self.ui.actionToggle_Protocol.triggered.connect(self.toggle_protocol)
        self.ui.action_delete_full_protocol.triggered.connect(self.delete_full_protocol)

        # Calculate the exact required height for content including layout margins
        content_height = self.ui.scrollAreaWidgetContents.sizeHint().height()
        # Restrict ScrollArea to match the exact content height
        self.ui.statusScrollArea.setFixedHeight(content_height)
        self.ui.scrollAreaWidgetContents.layout().addStretch()

        content_height = self.ui.baseNscrollAreaWidgetContents.sizeHint().height()
        # Restrict ScrollArea to match the exact content height
        self.ui.baseNscrollArea.setFixedHeight(content_height)
        self.ui.baseNscrollAreaWidgetContents.layout().addStretch()

        # Install event filter on buttonsFrame to catch resize events
        self.ui.buttonsFrame.installEventFilter(self)

        AppGlobals.input_box.setFocus()
        AppGlobals.input_box.selectAll()

    def statusbar_free_message(self, message: str):
        self.free_message_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
        self.free_message_label.setText(message)
        QTimer.singleShot(3000, self.clear_statusbar_free_message)

    def clear_statusbar_free_message(self):
        self.free_message_label.setText("")

    def poll_key_preselect(self):
        self.key_preselect.poll_keys()

    def delete_full_protocol(self):                        
        # Create a warning message box
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle("Warning")
        msg_box.setText("Are you sure you want to delete full calculation history?")
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)

        # Show the message box and get the user's response
        result = msg_box.exec()

        if result == QMessageBox.Yes:
            AppGlobals.history.clear()
            self.goto_calculator_mode()

    def connect_table_signals(self):
        AppGlobals.history.escPressed.connect(self.cell_esc_pressed)
        # AppGlobals.history.enterPressed.connect(self.cell_enter_pressed)
        # AppGlobals.table.shiftEnterPressed.connect(self.cell_shift_enter_pressed)
        # AppGlobals.table.shift_delete_pressed.connect(self.delete_rows_in_history)
        # AppGlobals.table.delete_pressed.connect(self.clear_cell_in_table)

    def cell_esc_pressed(self):
        self.goto_calculator_mode()

    def goto_calculator_mode(self):
        AppGlobals.input_box.setFocus()
        AppGlobals.input_box.selectAll()

    def cell_enter_pressed(self):
        self.paste_item_to_calculator()

    def read_settings(self):
        saved_text = self.settings.value("inputText", "0")
        imag_part = self.settings.value("imag_part", "0")
        try:
            AppGlobals.input_box.setText(saved_text)
            AppGlobals.input_imag_box.setText(imag_part)
            AppGlobals.input_box.trig_mode_init(self.settings.value("trig_mode"))
            AppGlobals.input_box.memory = float(self.settings.value("memory", 0.0))
            AppGlobals.input_imag_box.memory = float(self.settings.value("memory_imag", 0.0))

            AppGlobals.numeric_precision = self.settings.value("numeric_precision", 5, type=int)
            AppGlobals.timestamp_at_start = self.settings.value("timestamp_at_start", False, type=bool)
            AppGlobals.copy_to_clipboard_replace = self.settings.value("copy_to_clipboard_replace", False, type=bool)
            AppGlobals.paste_from_clipboard_replace = self.settings.value("paste_from_clipboard_replace", True, type=bool)
            AppGlobals.input_replace_decimal_separator = self.settings.value("input_replace_point", True, type=bool)
            AppGlobals.numlock_ac = self.settings.value("numlocK_ac", True, type=bool)
            AppGlobals.convert_angle_on_unit_change = self.settings.value("convert_angle", True, type=bool)
            AppGlobals.phy_const_index = self.settings.value("phy_const_index", 0, type=int)
            AppGlobals.unit_conversion_from = self.settings.value("unit_conversion_from", "in", type=str)
            AppGlobals.unit_conversion_to = self.settings.value("unit_conversion_to", "mm", type=str)

            AppGlobals.show_left_side_keyboard = self.settings.value("show_left_side_keyboard", True, type=bool)
            AppGlobals.show_numpad = self.settings.value("show_numpad", True, type=bool)

            AppGlobals.ratio_c_a = float(self.settings.value("ratio_c_a", 1.0))
            AppGlobals.ratio_c_b = float(self.settings.value("ratio_c_b", 2.0))
            AppGlobals.ratio_c_d = float(self.settings.value("ratio_c_d", 4.0))
            AppGlobals.ratio_d_a = float(self.settings.value("ratio_d_a", 5.0))
            AppGlobals.ratio_d_b = float(self.settings.value("ratio_d_b", 6.0))
            AppGlobals.ratio_d_c = float(self.settings.value("ratio_d_c", 7.0))

            AppGlobals.linear_x0 = float(self.settings.value("linear_x0", 1.0))
            AppGlobals.linear_y0 = float(self.settings.value("linear_y0", 2.0))
            AppGlobals.linear_x1 = float(self.settings.value("linear_x1", 3.0))
            AppGlobals.linear_y1 = float(self.settings.value("linear_y1", 4.0))
            AppGlobals.linear_a = float(self.settings.value("linear_a", 5.0))
            AppGlobals.linear_b = float(self.settings.value("linear_b", 6.0))

            AppGlobals.quadratic_a = float(self.settings.value("quadratic_a", 1.0))
            AppGlobals.quadratic_b = float(self.settings.value("quadratic_b", -3.0))
            AppGlobals.quadratic_c = float(self.settings.value("quadratic_c", 2.0))

            AppGlobals.lse_a1 = float(self.settings.value("lse_a1", 1.0))
            AppGlobals.lse_b1 = float(self.settings.value("lse_b1", 2.0))
            AppGlobals.lse_a2 = float(self.settings.value("lse_a2", 3.0))
            AppGlobals.lse_b2 = float(self.settings.value("lse_b2", 4.0))
            AppGlobals.lse_c1 = float(self.settings.value("lse_c1", 5.0))
            AppGlobals.lse_c2 = float(self.settings.value("lse_c2", 6.0))

            AppGlobals.show_binary_value = self.settings.value("show_binary_value", True, type=bool)
            AppGlobals.show_octal_value = self.settings.value("show_octal_value", True, type=bool)
            AppGlobals.show_decimal_value = self.settings.value("show_decimal_value", True, type=bool)
            AppGlobals.show_hex_value = self.settings.value("show_hex_value", True, type=bool)
            AppGlobals.show_word_size = self.settings.value("show_word_size", True, type=bool)

            AppGlobals.calc_mode = CalcMode(self.settings.value("calc_mode", CalcMode.scientific.value, type=int))
            AppGlobals.current_word_size = WordSize(self.settings.value("word_size", WordSize.BIT8.value, type=int))
            AppGlobals.number_base = NumberBase(self.settings.value("table_number_base", NumberBase.DEC.value, type=int))
            AppGlobals.complex_number_form = ComplexNumberForm(self.settings.value("complex_number_form", ComplexNumberForm.rectangular.value, type=int))
            AppGlobals.bitwise_shift = ShiftRotateOperation(self.settings.value("bitwise_shift", ShiftRotateOperation.arithmetic.value, type=int))
            AppGlobals.carry_flag = self.settings.value("carry_flag", 0, type=int)
            AppGlobals.base_n_signed = self.settings.value("base_n_signed", True, type=bool)

            AppGlobals.days_in_year = DaysInYear(self.settings.value("days_in_year", DaysInYear.days360.value, type=int))
            AppGlobals.payment_period = PaymentPeriod(self.settings.value("payment_period", PaymentPeriod.END.value, type=int))
            AppGlobals.days = int(self.settings.value("days", 120))
            AppGlobals.annual_rate = float(self.settings.value("annual_rate", 0.0))
            AppGlobals.pv = float(self.settings.value("PV", 0.0))
            AppGlobals.py = int(self.settings.value("py", 1))
            AppGlobals.cy = int(self.settings.value("cy", 1))
            AppGlobals.nper = float(self.settings.value("nper", 0.0))
            AppGlobals.pmt = float(self.settings.value("pmt", 0.0))
            AppGlobals.fv = float(self.settings.value("fv", 0.0))
            AppGlobals.p1 = int(self.settings.value("p1", 1))
            AppGlobals.p2 = int(self.settings.value("p2", 1))

            AppGlobals.tax_rate = float(self.settings.value("tax_rate", 19.0))

            self.UpdateUiTrigMode()

            geometry = self.settings.value("MainWindow/geometry", QByteArray())
            if not geometry.isEmpty():
                self.restoreGeometry(geometry)
            else:
                self.resize(617, 600)

            state = self.settings.value("MainWindow/windowState", QByteArray())
            if not state.isEmpty():
                self.restoreState(state)      

            AppGlobals.numeric_format = NumericFormat(self.settings.value("numeric_format", NumericFormat.general.value, type=int))
            AppGlobals.input_box.update_bg_color()
            AppGlobals.input_imag_box.update_bg_color()

        except Exception as err:
            AppGlobals.numeric_format = NumericFormat.normal
            print(f"Unexpected {err=}, {type(err)=}")

    def trig_mode_changed_over_keys(self):
        self.UpdateUiTrigMode()

    def UpdateUiTrigMode(self):
        match AppGlobals.input_box.trig_mode:
            case TrigMode.RAD:
                self.ui.action_RAD.setChecked(True)
                self.trig_mode_label.setText("RAD")
            case TrigMode.GRA:
                self.ui.action_GRA.setChecked(True)
                self.trig_mode_label.setText("GRA")
            case _:
                self.ui.action_DEG.setChecked(True)
                self.trig_mode_label.setText("DEG")

    def start_key_state_monitor(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_key_states)
        self.timer.start(500)   # Check every 500 ms

    def get_keyboard_layout_windows():
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        hkl = user32.GetKeyboardLayout(0)
        lang_id = hkl & 0xFFFF
        return lang_id

    def is_integer(self, val: str) -> bool:
        try:
            return float(val).is_integer()
        except ValueError:
            return False
      
    def update_input_boxes(self):
        # show image part of complex number only in complex numbers mode
        if AppGlobals.calc_mode is CalcMode.complex_numbers:
            if not self.ui.plusLabel.isVisible():
                self.ui.plusLabel.show()
            if not self.ui.inputImagTextEdit.isVisible():
                self.ui.inputImagTextEdit.show()
            if not self.ui.iLabel.isVisible():
                self.ui.iLabel.show()
        else:
            if self.ui.plusLabel.isVisible():
                self.ui.plusLabel.hide()
            if self.ui.inputImagTextEdit.isVisible():
                self.ui.inputImagTextEdit.hide()
            if self.ui.iLabel.isVisible():
                self.ui.iLabel.hide()

    def check_key_states(self):
        caps = self.get_key_state(0x14)      # CapsLock
        num = self.get_key_state(0x90)       # NumLock
        shift = self.get_async_state(0x10)   # Shift
        ctrl = self.get_async_state(0x11)    # Ctrl
        alt = self.get_async_state(0x12)     # Alt

        # Vertical text on left side
        if self.ui.calcModeLabel.text() != AppGlobals.calc_mode.status_text:
            self.ui.calcModeLabel.setText(AppGlobals.calc_mode.status_text)

        self.update_input_boxes()

        msg = f"CapsLock: {'ON' if caps else 'OFF'} | NumLock: {'ON' if num else 'OFF'} | " \
              f"Shift: {'DOWN' if shift else 'UP'} | Ctrl: {'DOWN' if ctrl else 'UP'} | Alt: {'DOWN' if alt else 'UP'}"
        
        if num:
            self.numlock_label.setText("")
        else:
            self.numlock_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
            self.numlock_label.setText("Numlock: OFF")

        if caps:
            self.capslock_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
            self.capslock_label.setText("Capslock: ON")
        else:
            self.capslock_label.setText("")

        # Validate number in input box, inform if invalid
        convert_ok = False
        s_temp = AppGlobals.input_box.text()
        number_temp, convert_ok = AppGlobals.to_number(s_temp)

        if AppGlobals.calc_mode == CalcMode.base_n:
            if self.ui.baseNscrollArea.isHidden():
                self.ui.baseNscrollArea.show()
        else:
            if self.ui.baseNscrollArea.isVisible():
                self.ui.baseNscrollArea.hide()

        if AppGlobals.calc_mode == CalcMode.complex_numbers:
            imag_part_temp, imag_part_ok = AppGlobals.to_number(AppGlobals.input_imag_box.text())
            convert_ok &= imag_part_ok

        if convert_ok:
            self.invalid_number_label.setText("")

            if AppGlobals.calc_mode is CalcMode.base_n:
                if number_temp.is_integer() and AppGlobals.is_number_out_of_range(number_temp):
                    self.invalid_number_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
                    self.invalid_number_label.setText("Out of range")

            if self.is_integer(number_temp):
                if AppGlobals.show_binary_value:
                    self.bin_label.setText(AppGlobals.to_format_string(number_temp, NumberBase.BIN))
                else:
                    self.bin_label.setText("")
                if AppGlobals.show_octal_value:
                    self.oct_label.setText(AppGlobals.to_format_string(number_temp, NumberBase.OCT))
                else:
                    self.oct_label.setText("")
                if AppGlobals.show_decimal_value:
                    self.dec_label.setText(AppGlobals.to_format_string(number_temp, NumberBase.DEC))
                else:
                    self.dec_label.setText("")
                if AppGlobals.show_hex_value:
                    self.hex_label.setText(AppGlobals.to_format_string(number_temp, NumberBase.HEX))
                else:
                    self.hex_label.setText("")
            else:
                if AppGlobals.show_binary_value:
                    self.bin_label.setText("0b---")
                else:
                    self.bin_label.setText("")
                if AppGlobals.show_octal_value:
                    self.oct_label.setText("0o---")
                else:
                    self.oct_label.setText("")
                if AppGlobals.show_decimal_value:
                    self.dec_label.setText("0d---")
                else:
                    self.dec_label.setText("")
                if AppGlobals.show_hex_value:
                    self.hex_label.setText("0x---")
                else:
                    self.hex_label.setText("")
        else:
            self.invalid_number_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
            self.invalid_number_label.setText("Invalid Number")
            if AppGlobals.show_binary_value:
                self.bin_label.setText("0b---")
            if AppGlobals.show_octal_value:
                self.oct_label.setText("0o---")
            if AppGlobals.show_decimal_value:
                self.dec_label.setText("0d---")
            if AppGlobals.show_hex_value:
                self.hex_label.setText("0x---")

        # Show word size in status bar
        if AppGlobals.show_word_size:
            if self.word_size_label.text != AppGlobals.current_word_size.status_text:
                self.word_size_label.setText(AppGlobals.current_word_size.status_text)
        else:
            if self.word_size_label.text != "":
                self.word_size_label.setText("")

        # Update menu for word size
        match AppGlobals.current_word_size:
            case WordSize.BIT16:
                if not self.ui.actionWord.isChecked():
                    self.ui.actionWord.setChecked(True)
            case WordSize.BIT32:
                if not self.ui.actionDWord.isChecked():
                    self.ui.actionDWord.setChecked(True)
            case WordSize.BIT64:
                if not self.ui.actionQWord.isChecked():
                    self.ui.actionQWord.setChecked(True)
            case _:
                if not self.ui.actionByte.isChecked():
                    self.ui.actionByte.setChecked(True)

        # Show number base in status bar
        if self.number_base_label.text != AppGlobals.number_base.status_text:
            self.number_base_label.setText(AppGlobals.number_base.status_text)
            self.number_base_label.set_base(AppGlobals.number_base)

        # Update menu for number base
        match AppGlobals.number_base:
            case NumberBase.DEC:
                if not self.ui.actionDecimal.isChecked():
                    self.ui.actionDecimal.setChecked(True)
            case NumberBase.BIN:
                if not self.ui.actionBinary.isChecked():
                    self.ui.actionBinary.setChecked(True)
            case NumberBase.OCT:
                if not self.ui.actionOctal.isChecked():
                    self.ui.actionOctal.setChecked(True)
            case NumberBase.HEX:
                if not self.ui.actionHexadecimal.isChecked():
                    self.ui.actionHexadecimal.setChecked(True)

        # Update menu for Calc Mode
        match AppGlobals.calc_mode:
            case CalcMode.base_n:
                if not self.ui.actionBaseNMode.isChecked():
                    self.ui.actionBaseNMode.setChecked(True)
            case CalcMode.complex_numbers:
                if not self.ui.actionComplexNumbersMode.isChecked():
                    self.ui.actionComplexNumbersMode.setChecked(True)
            case _:
                if not self.ui.actionScientificMode.isChecked():
                    self.ui.actionScientificMode.setChecked(True)

        # Update menu for Complex Number Form
        if AppGlobals.complex_number_form is ComplexNumberForm.rectangular:
            if not self.ui.actionRectangularForm.isChecked():
                self.ui.actionRectangularForm.setChecked(True)
        else:
            if not self.ui.actionPolarForm.isChecked():
                self.ui.actionPolarForm.setChecked(True)

        self.update_keyboard()
        self.update_complex_numbers()
        self.update_bitwise_shift_menu()

        # update memory status label
        full_memory_text = AppGlobals.memory_status_bar_text + AppGlobals.input_box.memory_to_format_string()
        if full_memory_text != self.memory_label.text():
            self.memory_label.setText(full_memory_text)

        if (0x0407 == MainWindow.get_keyboard_layout_windows()) or (0x0807 == MainWindow.get_keyboard_layout_windows()
                                                                    or (0x0C07 == MainWindow.get_keyboard_layout_windows())):
            # German keyboard layout
            if "Z" != self.ui.pushButtonZ.original_keyboard_text:
                self.ui.pushButtonZ.original_keyboard_text = "Z"
                self.ui.pushButtonZ.update()
            if "Y" != self.ui.pushButtonY.original_keyboard_text:
                self.ui.pushButtonY.original_keyboard_text = "Y"
                self.ui.pushButtonY.update()
        else:
            # Other keyboard layout (assumed QWERTY)
            if "Y" != self.ui.pushButtonZ.original_keyboard_text:
                self.ui.pushButtonZ.original_keyboard_text = "Y"
                self.ui.pushButtonZ.update()
            if "Z" != self.ui.pushButtonY.original_keyboard_text:
                self.ui.pushButtonY.original_keyboard_text = "Z"
                self.ui.pushButtonY.update()

    def update_complex_numbers(self):
        if AppGlobals.calc_mode is CalcMode.complex_numbers:
            if AppGlobals.complex_number_form is ComplexNumberForm.rectangular:
                if self.ui.plusLabel.text() != "+":
                    self.ui.plusLabel.setText("+");
                if not self.ui.iLabel.isVisible():
                    self.ui.iLabel.show()
                if AppGlobals.input_imag_box.text().startswith('-'):
                    if self.ui.plusLabel.isVisible():
                        self.ui.plusLabel.hide()
                else:
                    if not self.ui.plusLabel.isVisible():
                        self.ui.plusLabel.show()
            else:
                if self.ui.plusLabel.text() != "∠":
                    self.ui.plusLabel.setText("∠");
                if not self.ui.plusLabel.isVisible():
                    self.ui.plusLabel.show()
                if self.ui.iLabel.isVisible():
                    self.ui.iLabel.hide()

    def update_bitwise_shift_menu(self):
        match AppGlobals.bitwise_shift:
            case ShiftRotateOperation.logical:
                if not self.ui.actionLogicalShift.isChecked():
                    self.ui.actionLogicalShift.setChecked(True)
            case ShiftRotateOperation.circular:
                if not self.ui.actionCircularShift.isChecked():
                    self.ui.actionCircularShift.setChecked(True)
            case ShiftRotateOperation.circular_carry_bit:
                if not self.ui.actionCircularShiftCarry.isChecked():
                    self.ui.actionCircularShiftCarry.setChecked(True)
            case _:
                if not self.ui.actionArithmeticShift.isChecked():
                    self.ui.actionArithmeticShift.setChecked(True)
        if self.bitwise_shift_label.text() != AppGlobals.bitwise_shift.status_text:
            self.bitwise_shift_label.setText(AppGlobals.bitwise_shift.status_text)

        if AppGlobals.calc_mode is CalcMode.base_n and AppGlobals.bitwise_shift is ShiftRotateOperation.circular_carry_bit:
            if not self.carry_flag_label.isVisible():
                self.carry_flag_label.show()
        else:
            if self.carry_flag_label.isVisible():
                self.carry_flag_label.hide()

        if self.carry_flag_label.isVisible():
            text0 = "CF:0"
            text1 = "CF:1"
            if AppGlobals.carry_flag == 0:
                if self.carry_flag_label.text() != text0:
                    self.carry_flag_label.setText(text0)
            else:
                if self.carry_flag_label.text() != text1:
                    self.carry_flag_label.setText(text1)

        # Update menu actionSigned
        if AppGlobals.base_n_signed:
            if not self.ui.actionSigned.isChecked():
                self.ui.actionSigned.setChecked(True)
            if self.base_n_signed_label.text() != "Signed":
                self.base_n_signed_label.setText("Signed")
        else:
            if self.ui.actionSigned.isChecked():
                self.ui.actionSigned.setChecked(False)
            if self.base_n_signed_label.text() != "Unsigned":
                self.base_n_signed_label.setText("Unsigned")

    def update_keyboard(self):
        # Update keybord to input HEX numbers
        if AppGlobals.calc_mode == CalcMode.base_n:
            if self.ui.pushButtonA.base_operation != CalcOperations.number_A:
                self.init_keyboard()
                self.ui.pushButtonA.setText("A")
                self.ui.pushButtonA.base_operation = CalcOperations.number_A
                self.ui.pushButtonA.shift_operation = CalcOperations.convert_from_decimal
                self.ui.pushButtonA.shift_text = "0d"
                self.ui.pushButtonA.ctrl_operation = CalcOperations.convert_from_decimal
                self.ui.pushButtonA.ctrl_text = ""
                self.ui.pushButtonA.bg_color = self.number_key_color

            if self.ui.pushButtonB.text != "B":
                self.ui.pushButtonB.setText("B")
                self.ui.pushButtonB.base_operation = CalcOperations.number_B
                self.ui.pushButtonB.text_highlight_font = QFont("Helvetica", 10, QFont.Bold)
                self.ui.pushButtonB.text_font = QFont("Helvetica", 10)
                self.ui.pushButtonB.bg_color = self.number_key_color

            if self.ui.pushButtonC.base_operation != CalcOperations.number_C:
                self.ui.pushButtonC.base_operation = CalcOperations.number_C
                self.ui.pushButtonC.setText("C")
                self.ui.pushButtonC.bg_color = self.number_key_color

            if self.ui.pushButtonD.text != "D":
                self.ui.pushButtonD.setText("D")
                self.ui.pushButtonD.base_operation = CalcOperations.number_D
                self.ui.pushButtonD.shift_operation = CalcOperations.left_shift
                self.ui.pushButtonD.shift_text = "<<"
                self.ui.pushButtonD.shift_text_alignment = Qt.AlignHCenter
                self.ui.pushButtonD.ctrl_text = ""
                self.ui.pushButtonD.ctrl_operation = CalcOperations.left_shift
                self.ui.pushButtonD.bg_color = self.number_key_color

            if self.ui.pushButtonE.base_operation != CalcOperations.number_E:
                self.ui.pushButtonE.base_operation = CalcOperations.number_E
                self.ui.pushButtonE.setText("E")
                self.ui.pushButtonE.bg_color = self.number_key_color
                self.ui.pushButtonE.ctrl_shift_operation = CalcOperations.word_size_word
                self.ui.pushButtonE.ctrl_shift_text = "Word"

            if self.ui.pushButtonT.base_operation is not CalcOperations.NOT:
                self.ui.pushButtonT.base_operation = CalcOperations.NOT
                self.ui.pushButtonT.setText("NOT")
                self.ui.pushButtonT.shift_operation = CalcOperations.convert_from_octal
                self.ui.pushButtonT.shift_text = "0o"
                self.ui.pushButtonT.ctrl_operation = CalcOperations.convert_from_octal
                self.ui.pushButtonT.ctrl_text = ""
                self.ui.pushButtonT.shift_text_alignment = Qt.AlignHCenter
                self.ui.pushButtonT.ctrl_shift_text = "QWord"
                self.ui.pushButtonT.ctrl_shift_operation = CalcOperations.word_size_qword

            if self.ui.pushButtonG.base_operation is not CalcOperations.NEG:
                self.ui.pushButtonG.base_operation = CalcOperations.NEG
                self.ui.pushButtonG.setText("NEG")
                self.ui.pushButtonG.shift_operation = CalcOperations.toggle_base_n_sign
                self.ui.pushButtonG.shift_text = "Sign"
                self.ui.pushButtonG.shift_text_alignment = Qt.AlignHCenter
                self.ui.pushButtonG.ctrl_operation = CalcOperations.toggle_base_n_sign
                self.ui.pushButtonG.ctrl_text = ""

            if self.ui.pushButtonF.text != "F":
                self.ui.pushButtonF.setText("F")
                self.ui.pushButtonF.base_operation = CalcOperations.number_F
                self.ui.pushButtonF.shift_operation = CalcOperations.right_shift
                self.ui.pushButtonF.shift_text = ">>"
                self.ui.pushButtonF.ctrl_operation = CalcOperations.right_shift
                self.ui.pushButtonF.ctrl_text = ""

            if self.ui.pushButtonW.base_operation is not CalcOperations.AND:
                self.ui.pushButtonW.base_operation = CalcOperations.AND
                self.ui.pushButtonW.setText("AND")
                self.ui.pushButtonW.shift_operation = CalcOperations.NAND
                self.ui.pushButtonW.shift_text = "NAND"
                self.ui.pushButtonW.shift_text_alignment = Qt.AlignLeft
                self.ui.pushButtonW.ctrl_text_alignment = Qt.AlignRight
                self.ui.pushButtonW.ctrl_shift_operation = CalcOperations.word_size_byte
                self.ui.pushButtonW.ctrl_shift_text = "Byte"

            if self.ui.pushButtonR.base_operation is not CalcOperations.OR:
                self.ui.pushButtonR.base_operation = CalcOperations.OR
                self.ui.pushButtonR.setText("OR")
                self.ui.pushButtonR.shift_operation = CalcOperations.NOR
                self.ui.pushButtonR.shift_text = "NOR"

            if self.ui.pushButtonQ.base_operation is not CalcOperations.AC:
                self.ui.pushButtonQ.base_operation = CalcOperations.AC
                self.ui.pushButtonQ.setText("AC")
                self.ui.pushButtonQ.ctrl_operation = CalcOperations.C
                self.ui.pushButtonQ.ctrl_text = "Clear"
                self.ui.pushButtonQ.bg_color = self.c_ac_bg_color

            if self.ui.pushButtonS.base_operation is not CalcOperations.XOR:
                self.ui.pushButtonS.base_operation = CalcOperations.XOR
                self.ui.pushButtonS.setText("XOR")
                self.ui.pushButtonS.shift_operation = CalcOperations.XNOR
                self.ui.pushButtonS.shift_text = "XNOR"
                self.ui.pushButtonS.ctrl_operation = CalcOperations.XNOR
                self.ui.pushButtonS.ctrl_text = ""

            if self.ui.pushButtonY.base_operation is not CalcOperations.ctrl_hold:
                self.ui.pushButtonY.base_operation = CalcOperations.ctrl_hold
                self.ui.pushButtonY.setText("3rd")
                self.ui.pushButtonY.bg_color = self.second_function_bg_color

            if self.ui.pushButtonV.ctrl_shift_operation is not CalcOperations.number_base_octal:
                self.ui.pushButtonV.ctrl_shift_operation = CalcOperations.number_base_octal
                self.ui.pushButtonV.ctrl_shift_text = "Oct"

        elif AppGlobals.calc_mode == CalcMode.complex_numbers:
            if self.ui.pushButton5.shift_operation != CalcOperations.input_complex_number_in_rectangular_form:
                self.init_keyboard()
                self.ui.pushButton5.shift_operation = CalcOperations.input_complex_number_in_rectangular_form
                self.ui.pushButton5.shift_text = "i"

                self.ui.pushButtonG.ctrl_text = "∠"
                self.ui.pushButtonG.ctrl_operation = CalcOperations.input_complex_number_in_polar_form

                self.ui.pushButtonPlusNumpad.ctrl_shift_text = "R↔P"
                self.ui.pushButtonPlusNumpad.ctrl_shift_operation = CalcOperations.complex_rect_polar_history

                self.ui.pushButtonMultiplyNumpad.ctrl_shift_text = "i"
                self.ui.pushButtonMultiplyNumpad.ctrl_shift_operation = CalcOperations.input_complex_number_in_rectangular_form

                self.ui.pushButton0numpad.ctrl_shift_text = "Sci"
                self.ui.pushButton0numpad.ctrl_shift_operation = CalcOperations.calc_mode_scientific

                self.ui.pushButton8numpad.ctrl_shift_text = "Rect"
                self.ui.pushButton8numpad.ctrl_shift_operation = CalcOperations.rectangular_form_complex_number

                self.ui.pushButton9numpad.ctrl_shift_text = "Polar"
                self.ui.pushButton9numpad.ctrl_shift_operation = CalcOperations.polar_form_complex_number

                self.ui.pushButtonDivisionNumpad.ctrl_shift_text = "∠"
                self.ui.pushButtonDivisionNumpad.ctrl_shift_operation = CalcOperations.input_complex_number_in_polar_form

                self.ui.pushButtonB.ctrl_text = "R↔P"
                self.ui.pushButtonB.ctrl_operation = CalcOperations.complex_rect_polar_history

                self.ui.pushButtonR.ctrl_shift_text = "Rect"
                self.ui.pushButtonR.ctrl_shift_operation = CalcOperations.rectangular_form_complex_number

                self.ui.pushButtonE.ctrl_shift_text = "Polar"
                self.ui.pushButtonE.ctrl_shift_operation = CalcOperations.polar_form_complex_number

                self.ui.pushButtonW.ctrl_shift_text = "Conj"
                self.ui.pushButtonW.ctrl_shift_operation = CalcOperations.conjugate

                self.ui.pushButton0numpad.ctrl_shift_text = "Conj"
                self.ui.pushButton0numpad.ctrl_shift_operation = CalcOperations.conjugate
        else:
            if self.ui.pushButtonA.text != "AC":
                self.init_keyboard()

    def get_key_state(self, key_code):
        return bool(ctypes.windll.user32.GetKeyState(key_code) & 0x0001)

    def get_async_state(self, key_code):
        return bool(ctypes.windll.user32.GetAsyncKeyState(key_code) & 0x8000)         

    def show_about_dialog(self):
        about_dialog = AboutDialog(self)
        about_dialog.exec()

    def numeric_format(self):
        AppGlobals.input_box.exec_numeric_format()

    def update_numeric_format_label(self):
        match AppGlobals.numeric_format:
            case NumericFormat.general:
                self.numeric_format_label.setText("General: " + str(AppGlobals.numeric_precision))
            case NumericFormat.fixed:
                self.numeric_format_label.setText("Fixed point: " + str(AppGlobals.numeric_precision))
            case NumericFormat.scientific:
                self.numeric_format_label.setText("Scientific: " + str(AppGlobals.numeric_precision))
            case NumericFormat.engineering:
                self.numeric_format_label.setText("Engineering: " + str(AppGlobals.numeric_precision))
            case _:
                self.numeric_format_label.setText("Normal")

    def show_help(self):
        help_path = AppGlobals.resource_path("help/site/index.html")

        if os.path.exists(help_path):
            webbrowser.open(f"file:///{help_path}")
        else:
            # Optional: Add a warning dialog here
            print("Help file not found. Run `mkdocs build` first.")
            QMessageBox.information(self, "Path not found!", help_path)

    def closeEvent(self, event):
        self.settings.setValue("inputText", AppGlobals.input_box.text())
        self.settings.setValue("imag_part", AppGlobals.input_imag_box.text())
        self.settings.setValue("trig_mode", AppGlobals.input_box.trig_mode.value)
        self.settings.setValue("word_size", AppGlobals.current_word_size.value)
        self.settings.setValue("table_number_base", AppGlobals.number_base.value)
        self.settings.setValue("calc_mode", AppGlobals.calc_mode.value)
        self.settings.setValue("complex_number_form", AppGlobals.complex_number_form.value)

        self.settings.setValue("memory", AppGlobals.input_box.memory)
        self.settings.setValue("memory_imag", AppGlobals.input_imag_box.memory)

        self.settings.setValue("numeric_format", AppGlobals.numeric_format.value)
        self.settings.setValue("numeric_precision", AppGlobals.numeric_precision)
        self.settings.setValue("timestamp_at_start", AppGlobals.timestamp_at_start)
        self.settings.setValue("copy_to_clipboard_replace", AppGlobals.copy_to_clipboard_replace)
        self.settings.setValue("paste_from_clipboard_replace", AppGlobals.paste_from_clipboard_replace)
        self.settings.setValue("input_replace_point", AppGlobals.input_replace_decimal_separator)
        self.settings.setValue("numlocK_ac", AppGlobals.numlock_ac)
        self.settings.setValue("convert_angle", AppGlobals.convert_angle_on_unit_change)
        self.settings.setValue("phy_const_index", AppGlobals.phy_const_index)
        self.settings.setValue("unit_conversion_from", AppGlobals.unit_conversion_from)
        self.settings.setValue("unit_conversion_to", AppGlobals.unit_conversion_to)

        self.settings.setValue("MainWindow/geometry", self.saveGeometry())
        self.settings.setValue("MainWindow/windowState", self.saveState())

        self.settings.setValue("show_left_side_keyboard", AppGlobals.show_left_side_keyboard)
        self.settings.setValue("show_numpad", AppGlobals.show_numpad)

        self.settings.setValue("ratio_c_a", AppGlobals.ratio_c_a)
        self.settings.setValue("ratio_c_b", AppGlobals.ratio_c_b)
        self.settings.setValue("ratio_c_d", AppGlobals.ratio_c_d)
        self.settings.setValue("ratio_d_a", AppGlobals.ratio_d_a)
        self.settings.setValue("ratio_d_b", AppGlobals.ratio_d_b)
        self.settings.setValue("ratio_d_c", AppGlobals.ratio_d_c)

        self.settings.setValue("linear_x0", AppGlobals.linear_x0)
        self.settings.setValue("linear_y0", AppGlobals.linear_y0)
        self.settings.setValue("linear_x1", AppGlobals.linear_x1)
        self.settings.setValue("linear_y1", AppGlobals.linear_y1)
        self.settings.setValue("linear_a", AppGlobals.linear_a)
        self.settings.setValue("linear_b", AppGlobals.linear_b)

        self.settings.setValue("quadratic_a", AppGlobals.quadratic_a)
        self.settings.setValue("quadratic_b", AppGlobals.quadratic_b)
        self.settings.setValue("quadratic_c", AppGlobals.quadratic_c)

        self.settings.setValue("lse_a1", AppGlobals.lse_a1)
        self.settings.setValue("lse_b1", AppGlobals.lse_b1)
        self.settings.setValue("lse_a2", AppGlobals.lse_a2)
        self.settings.setValue("lse_b2", AppGlobals.lse_b2)
        self.settings.setValue("lse_c1", AppGlobals.lse_c1)
        self.settings.setValue("lse_c2", AppGlobals.lse_c2)

        self.settings.setValue("show_binary_value", AppGlobals.show_binary_value)
        self.settings.setValue("show_octal_value", AppGlobals.show_octal_value)
        self.settings.setValue("show_decimal_value", AppGlobals.show_decimal_value)
        self.settings.setValue("show_hex_value", AppGlobals.show_hex_value)
        self.settings.setValue("show_word_size", AppGlobals.show_word_size)
        self.settings.setValue("bitwise_shift", AppGlobals.bitwise_shift.value)
        self.settings.setValue("carry_flag", AppGlobals.carry_flag)
        self.settings.setValue("base_n_signed", AppGlobals.base_n_signed)

        self.settings.setValue("tax_rate", AppGlobals.tax_rate)

        self.settings.setValue("days_in_year", AppGlobals.days_in_year.value)
        self.settings.setValue("payment_period", AppGlobals.payment_period.value)
        self.settings.setValue("days", AppGlobals.days)
        self.settings.setValue("annual_rate", AppGlobals.annual_rate)
        self.settings.setValue("PV", AppGlobals.pv)
        self.settings.setValue("py", AppGlobals.py)
        self.settings.setValue("cy", AppGlobals.cy)
        self.settings.setValue("nper", AppGlobals.nper)
        self.settings.setValue("pmt", AppGlobals.pmt)
        self.settings.setValue("fv", AppGlobals.fv)
        self.settings.setValue("p1", AppGlobals.p1)
        self.settings.setValue("p2", AppGlobals.p2)

        self.save_table_data()

        super().closeEvent(event)

    def save_table_data(self):
        os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
        html_content = AppGlobals.history.toHtml()

        # Write content to file using UTF-8 encoding
        with open(self.save_path, "w", encoding="utf-8") as file:
            file.write(html_content)        

    def load_table_data(self):
        file_path = Path(self.save_path)
        if file_path.is_file():
            # Read content from file
            with open(self.save_path, "r", encoding="utf-8") as file:
                html_content = file.read()
            # Set loaded HTML back into browser
            AppGlobals.history.setHtml(html_content)

  # --- New Slot Method to update buttons ---
    def updateButtonsForShift(self, is_shift_pressed: bool):
        print(f"MainWindow received Shift status: {is_shift_pressed}")

        if is_shift_pressed:
            for button in self.button_list:
                button.shift = True
        else:
            for button in self.button_list:
                button.shift = False

    def updateButtonsForShiftHold(self):
        for button in self.button_list:
            button.shift_hold = AppGlobals.shift_hold

  # --- New Slot Method to update buttons ---
    def updateButtonsForCtrl(self, is_ctrl_pressed: bool):
        """
        Slot to update the state or text of buttons in MainWindow
        based on the Shift key's pressed status.
        """
        print(f"MainWindow received Ctrl status: {is_ctrl_pressed}")

        if is_ctrl_pressed:
            for button in self.button_list:
                button.ctrl = True
        else:
            for button in self.button_list:
                button.ctrl = False

    # --- End New Slot Method ---

    # --- New Slot Method to update buttons for physical Shift key status ---
    def updateButtonsForPhysicalShift(self, is_physical_shift_pressed: bool):
        """
        Slot to update the state or text of buttons in MainWindow
        based on the physical Shift key's pressed status.
        This is separate from the logical Shift status to allow for
        features like sticky keys or shift lock.
        """
        print(f"MainWindow received Physical Shift status: {is_physical_shift_pressed}")

        if is_physical_shift_pressed:
            for button in self.button_list:
                button.physical_shift = True
        else:
            for button in self.button_list:
                button.physical_shift = False

    def memory_changed(self, sMemory: str):
        self.memory_label.setText(AppGlobals.memory_status_bar_text + sMemory)

    def statusbar_changed(self):            
        self.update_numeric_format_label()
        # update memory
        self.memory_changed(AppGlobals.input_box.memory_to_format_string())

    def change_mode(self):
        #print("input_box_focus_out")
        if AppGlobals.history.hasFocus():
            self.mode_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
            self.mode_label.setText("Calculation History")
        else:
            self.mode_label.setText("")

    def input_box_focus_in(self):
        #print("input_box_focus_in")
        if AppGlobals.history.hasFocus():
            self.mode_label.setStyleSheet(self.status_label_current_stylesheet + "background-color: yellow;")
            self.mode_label.setText("Calculation History")
        else:
            self.mode_label.setText("")

    def mode_deg(self):
        AppGlobals.input_box.trig_mode = TrigMode.DEG
        self.UpdateUiTrigMode()

    def mode_rad(self):
        AppGlobals.input_box.trig_mode = TrigMode.RAD
        self.UpdateUiTrigMode()

    def mode_gra(self):
        AppGlobals.input_box.trig_mode = TrigMode.GRA
        self.UpdateUiTrigMode()

    def convert_to_deg(self):
        AppGlobals.input_box.exec_convert_to_deg()

    def convert_to_rad(self):
        AppGlobals.input_box.exec_convert_to_rad()

    def convert_to_gra(self):
        AppGlobals.input_box.exec_convert_to_gra()

    def set_number_base_decimal(self):
        AppGlobals.input_box.set_base(NumberBase.DEC)

    def set_number_base_binary(self):
        AppGlobals.input_box.set_base(NumberBase.BIN)

    def set_number_base_octal(self):
        AppGlobals.input_box.set_base(NumberBase.OCT)

    def set_number_base_hexadecimal(self):
        AppGlobals.input_box.set_base(NumberBase.HEX)

    def set_word_size_byte(self):
        AppGlobals.current_word_size = WordSize.BIT8

    def set_word_size_word(self):
        AppGlobals.current_word_size = WordSize.BIT16

    def set_word_size_dword(self):
        AppGlobals.current_word_size = WordSize.BIT32

    def set_word_size_qword(self):
        AppGlobals.current_word_size = WordSize.BIT64

    def set_bitwise_shift_arithmetic(self):
        AppGlobals.input_box.button_clicked(CalcOperations.bitwise_shift_arithmetic)

    def set_bitwise_shift_logical(self):
        AppGlobals.input_box.button_clicked(CalcOperations.bitwise_shift_logical)

    def set_bitwise_shift_circular(self):
        AppGlobals.input_box.button_clicked(CalcOperations.bitwise_shift_circular)

    def set_bitwise_shift_circular_carry(self):
        AppGlobals.input_box.button_clicked(CalcOperations.bitwise_shift_circular_carry)

    def toggle_carry_flag(self):
        AppGlobals.input_box.button_clicked(CalcOperations.toggle_carry_flag)

    def toggle_base_n_signed(self):
        AppGlobals.input_box.button_clicked(CalcOperations.toggle_base_n_sign)

    def set_scientific_mode(self):
        AppGlobals.input_box.exec_scientific_mode()

    def set_base_n_mode(self):
        AppGlobals.input_box.exec_base_n_mode()

    def set_complex_numbers_mode(self):
        AppGlobals.input_box.exec_complex_numbers_mode()

    def set_rectangular_form_complex_number(self):
        AppGlobals.input_box.button_clicked(CalcOperations.rectangular_form_complex_number)

    def set_polar_form_complex_number(self):
        AppGlobals.input_box.button_clicked(CalcOperations.polar_form_complex_number)

    def showEvent(self, event):
        super().showEvent(event)

        if not self.initialized:
            self.initialized = True
            QTimer.singleShot(0, self.after_mainwindow_show)

    def after_mainwindow_show(self):
        self.memory_changed(AppGlobals.input_box.memory_to_format_string())
        self.update_numeric_format_label()
        self.update_numpad_position()
        if AppGlobals.timestamp_at_start:
            self.date_time_stamp()
        # Ensure view scrolls to bottom
        AppGlobals.history.ensureCursorVisible()            

    def date_time_stamp(self):
        AppGlobals.input_box.exec_date_time_stamp()

    def trig_mode_label_clicked(self):
        match AppGlobals.input_box.trig_mode:
            case TrigMode.DEG:
                AppGlobals.input_box.trig_mode = TrigMode.RAD
            case TrigMode.RAD:
                AppGlobals.input_box.trig_mode = TrigMode.GRA
            case _:
                AppGlobals.input_box.trig_mode = TrigMode.DEG

        self.UpdateUiTrigMode()

    def word_size_label_clicked(self):
        # Cycle through word sizes
        word_sizes = list(WordSize)
        current_index = word_sizes.index(AppGlobals.current_word_size)
        next_index = (current_index + 1) % len(word_sizes)
        AppGlobals.current_word_size = word_sizes[next_index]
        self.word_size_label.setText(AppGlobals.current_word_size.status_text)

    def bitwise_shift_label_clicked(self):
        # Cycle through bitwise shift modes
        l = list(ShiftRotateOperation)
        i = l.index(AppGlobals.bitwise_shift)
        next_index = (i + 1) % len(l)
        AppGlobals.bitwise_shift = l[next_index]
#        self.bitwise_shift_label.setText(AppGlobals.bitwise_shift.status_text)
        self.update_bitwise_shift_menu()

    def carry_flag_label_clicked(self):
        AppGlobals.input_box.button_clicked(CalcOperations.toggle_carry_flag)
        self.update_bitwise_shift_menu()

    def number_base_label_clicked(self):
        # Cycle through number bases
        number_bases = list(NumberBase)
        current_index = number_bases.index(AppGlobals.number_base)
        next_index = (current_index + 1) % len(number_bases)
        AppGlobals.input_box.set_base(number_bases[next_index])
        self.number_base_label.setText(AppGlobals.number_base.status_text)
        self.check_key_states()

    def memory_label_clicked(self):
        AppGlobals.input_box.exec_MR()

    def numeric_format_clicked(self):
        self.numeric_format()

    def toggle_protocol(self):
        AppGlobals.input_box.exec_toggle_table()

    def numpad_keys(self):
        self.ui.pushButton0numpad.row = 4
        self.ui.pushButton0numpad.column = 0
        self.ui.pushButton0numpad.norm_width = 2
        self.ui.pushButton0numpad.bg_color = self.number_key_color
        self.ui.pushButton0numpad.shift_text = "EE"
        self.ui.pushButton0numpad.ctrl_text = "X↔M"
        self.ui.pushButton0numpad.ctrl_shift_text = "nCr"
        self.ui.pushButton0numpad.base_operation = CalcOperations.number_0
        self.ui.pushButton0numpad.shift_operation = CalcOperations.exponent
        self.ui.pushButton0numpad.ctrl_operation = CalcOperations.memory_swap
        self.ui.pushButton0numpad.ctrl_shift_operation = CalcOperations.combination
        UiGlobals.pushButton0numpad = self.ui.pushButton0numpad
        self.numpad_button_list.append(self.ui.pushButton0numpad)

        self.ui.pushButton1numpad.row = 3
        self.ui.pushButton1numpad.column = 0
        self.ui.pushButton1numpad.bg_color = self.number_key_color
        self.ui.pushButton1numpad.shift_text = "1/x"
        self.ui.pushButton1numpad.ctrl_text = "n!"
        self.ui.pushButton1numpad.ctrl_shift_text = "DEG"
        self.ui.pushButton1numpad.base_operation = CalcOperations.number_1
        self.ui.pushButton1numpad.shift_operation = CalcOperations.reciprocal
        self.ui.pushButton1numpad.ctrl_operation = CalcOperations.factorial
        self.ui.pushButton1numpad.ctrl_shift_operation = CalcOperations.trig_mode_deg
        UiGlobals.pushButton1numpad = self.ui.pushButton1numpad
        self.numpad_button_list.append(self.ui.pushButton1numpad)

        self.ui.pushButton2numpad.row = 3
        self.ui.pushButton2numpad.column = 1
        self.ui.pushButton2numpad.bg_color = self.number_key_color
        self.ui.pushButton2numpad.shift_text = "√"
        self.ui.pushButton2numpad.ctrl_text = "x²"
        self.ui.pushButton2numpad.ctrl_shift_text = "RAD"
        self.ui.pushButton2numpad.base_operation = CalcOperations.number_2
        self.ui.pushButton2numpad.shift_operation = CalcOperations.sqrt
        self.ui.pushButton2numpad.ctrl_operation = CalcOperations.square
        self.ui.pushButton2numpad.ctrl_shift_operation = CalcOperations.trig_mode_rad
        UiGlobals.pushButton2numpad = self.ui.pushButton2numpad
        self.numpad_button_list.append(self.ui.pushButton2numpad)

        self.ui.pushButton3numpad.row = 3
        self.ui.pushButton3numpad.column = 2
        self.ui.pushButton3numpad.bg_color = self.number_key_color
        self.ui.pushButton3numpad.shift_text = "³√x"
        self.ui.pushButton3numpad.ctrl_text = "x³"
        self.ui.pushButton3numpad.ctrl_shift_text = "GRA"
        self.ui.pushButton3numpad.base_operation = CalcOperations.number_3
        self.ui.pushButton3numpad.shift_operation = CalcOperations.cube_root
        self.ui.pushButton3numpad.ctrl_operation = CalcOperations.cube
        self.ui.pushButton3numpad.ctrl_shift_operation = CalcOperations.trig_mode_gra
        UiGlobals.pushButton3numpad = self.ui.pushButton3numpad
        self.numpad_button_list.append(self.ui.pushButton3numpad)

        self.ui.pushButton4numpad.row = 2
        self.ui.pushButton4numpad.column = 0
        self.ui.pushButton4numpad.bg_color = self.number_key_color
        self.ui.pushButton4numpad.shift_text = "sin"
        self.ui.pushButton4numpad.ctrl_text = "-1"
        self.ui.pushButton4numpad.ctrl_shift_text = "sinh"
        self.ui.pushButton4numpad.base_operation = CalcOperations.number_4
        self.ui.pushButton4numpad.shift_operation = CalcOperations.sin
        self.ui.pushButton4numpad.ctrl_operation = CalcOperations.arcsin
        self.ui.pushButton4numpad.ctrl_shift_operation = CalcOperations.sinh
        UiGlobals.pushButton4numpad = self.ui.pushButton4numpad
        self.numpad_button_list.append(self.ui.pushButton4numpad)

        self.ui.pushButton5numpad.row = 2
        self.ui.pushButton5numpad.column = 1
        self.ui.pushButton5numpad.bg_color = self.home_row_color
        self.ui.pushButton5numpad.shift_text = "cos"
        self.ui.pushButton5numpad.ctrl_text = "-1"
        self.ui.pushButton5numpad.ctrl_shift_text = "cosh"
        self.ui.pushButton5numpad.base_operation = CalcOperations.number_5
        self.ui.pushButton5numpad.shift_operation = CalcOperations.cos
        self.ui.pushButton5numpad.ctrl_operation = CalcOperations.arccos
        self.ui.pushButton5numpad.ctrl_shift_operation = CalcOperations.cosh
        UiGlobals.pushButton5numpad = self.ui.pushButton5numpad
        self.numpad_button_list.append(self.ui.pushButton5numpad)

        self.ui.pushButton6numpad.row = 2
        self.ui.pushButton6numpad.column = 2
        self.ui.pushButton6numpad.bg_color = self.number_key_color
        self.ui.pushButton6numpad.shift_text = "tan"
        self.ui.pushButton6numpad.ctrl_text = "-1"
        self.ui.pushButton6numpad.ctrl_shift_text = "tanh"
        self.ui.pushButton6numpad.base_operation = CalcOperations.number_6
        self.ui.pushButton6numpad.shift_operation = CalcOperations.tan
        self.ui.pushButton6numpad.ctrl_operation = CalcOperations.arctan
        self.ui.pushButton6numpad.ctrl_shift_operation = CalcOperations.tanh
        UiGlobals.pushButton6numpad = self.ui.pushButton6numpad
        self.numpad_button_list.append(self.ui.pushButton6numpad)

        self.ui.pushButton7numpad.row = 1
        self.ui.pushButton7numpad.column = 0
        self.ui.pushButton7numpad.bg_color = self.number_key_color
        self.ui.pushButton7numpad.shift_text = "ln"
        self.ui.pushButton7numpad.ctrl_text = "e^x"
        self.ui.pushButton7numpad.ctrl_shift_text = "nPr"
        self.ui.pushButton7numpad.base_operation = CalcOperations.number_7
        self.ui.pushButton7numpad.shift_operation = CalcOperations.ln
        self.ui.pushButton7numpad.ctrl_operation = CalcOperations.ex
        self.ui.pushButton7numpad.ctrl_shift_operation = CalcOperations.permutation
        UiGlobals.pushButton7numpad = self.ui.pushButton7numpad
        self.numpad_button_list.append(self.ui.pushButton7numpad)

        self.ui.pushButton8numpad.row = 1
        self.ui.pushButton8numpad.column = 1
        self.ui.pushButton8numpad.bg_color = self.number_key_color
        self.ui.pushButton8numpad.shift_text = "("
        self.ui.pushButton8numpad.ctrl_text = "MS"
        self.ui.pushButton8numpad.ctrl_shift_text = "R→P"
        self.ui.pushButton8numpad.base_operation = CalcOperations.number_8
        self.ui.pushButton8numpad.shift_operation = CalcOperations.opening_bracket
        self.ui.pushButton8numpad.ctrl_operation = CalcOperations.MS
        self.ui.pushButton8numpad.ctrl_shift_operation = CalcOperations.rectangular_to_polar
        UiGlobals.pushButton8numpad = self.ui.pushButton8numpad
        self.numpad_button_list.append(self.ui.pushButton8numpad)

        self.ui.pushButton9numpad.row = 1
        self.ui.pushButton9numpad.column = 2
        self.ui.pushButton9numpad.bg_color = self.number_key_color
        self.ui.pushButton9numpad.shift_text = ")"
        self.ui.pushButton9numpad.ctrl_text = "MR"
        self.ui.pushButton9numpad.ctrl_shift_text = "P→R"
        self.ui.pushButton9numpad.base_operation = CalcOperations.number_9
        self.ui.pushButton9numpad.shift_operation = CalcOperations.closing_bracket
        self.ui.pushButton9numpad.ctrl_operation = CalcOperations.MR
        self.ui.pushButton9numpad.ctrl_shift_operation = CalcOperations.polar_to_rectangular
        UiGlobals.pushButton9numpad = self.ui.pushButton9numpad
        self.numpad_button_list.append(self.ui.pushButton9numpad)

        self.ui.pushButtonAC.row = 0
        self.ui.pushButtonAC.column = 0
        self.ui.pushButtonAC.setText("AC")
        self.ui.pushButtonAC.bg_color = self.c_ac_bg_color
        self.ui.pushButtonAC.shift_text = "C"
        self.ui.pushButtonAC.ctrl_text = "C"
        self.ui.pushButtonAC.base_operation = CalcOperations.AC
        self.ui.pushButtonAC.shift_operation = CalcOperations.C
        self.ui.pushButtonAC.ctrl_operation = CalcOperations.C
        UiGlobals.pushButtonAC = self.ui.pushButtonAC
        self.numpad_button_list.append(self.ui.pushButtonAC)

        self.ui.pushButtonBackspace.row = 0
        if AppGlobals.right_side_keyboard_visible:
            self.ui.pushButtonBackspace.column = 12
        else:
            self.ui.pushButtonBackspace.column = 6
        self.ui.pushButtonBackspace.setText("⌫")
        self.ui.pushButtonBackspace.bg_color = self.c_ac_bg_color
        self.ui.pushButtonBackspace.shift_text = "DO"
        self.ui.pushButtonBackspace.ctrl_text = "DL"
        self.ui.pushButtonBackspace.base_operation = CalcOperations.backspace
        self.ui.pushButtonBackspace.shift_operation = CalcOperations.del_operation
        self.ui.pushButtonBackspace.ctrl_operation = CalcOperations.del_last_line
        UiGlobals.pushButtonBackspace = self.ui.pushButtonBackspace
        self.leftside_button_list.append(self.ui.pushButtonBackspace)

        self.ui.pushButtonCommaNumpad.row = 4
        self.ui.pushButtonCommaNumpad.column = 2
        self.ui.pushButtonCommaNumpad.bg_color = self.number_key_color
        self.ui.pushButtonCommaNumpad.shift_text = "⌫"
        self.ui.pushButtonCommaNumpad.ctrl_text = "DO"
        self.ui.pushButtonCommaNumpad.ctrl_shift_text = "DL"
        self.ui.pushButtonCommaNumpad.base_operation = CalcOperations.comma
        self.ui.pushButtonCommaNumpad.shift_operation = CalcOperations.backspace
        self.ui.pushButtonCommaNumpad.ctrl_operation = CalcOperations.del_operation
        self.ui.pushButtonCommaNumpad.ctrl_shift_operation = CalcOperations.del_last_line
        UiGlobals.pushButtonCommaNumpad = self.ui.pushButtonCommaNumpad
        self.numpad_button_list.append(self.ui.pushButtonCommaNumpad)

        self.ui.pushButtonMinusNumpad.row = 0
        self.ui.pushButtonMinusNumpad.column = 3
        self.ui.pushButtonMinusNumpad.bg_color = self.arithmetic_operation_color
        self.ui.pushButtonMinusNumpad.shift_text = "(-)"
        self.ui.pushButtonMinusNumpad.ctrl_text = "M-"
        self.ui.pushButtonMinusNumpad.ctrl_shift_text = "+/-"
        self.ui.pushButtonMinusNumpad.base_operation = CalcOperations.Minus
        self.ui.pushButtonMinusNumpad.shift_operation = CalcOperations.insert_minus
        self.ui.pushButtonMinusNumpad.ctrl_operation = CalcOperations.M_minus
        self.ui.pushButtonMinusNumpad.ctrl_shift_operation = CalcOperations.sign_change
        UiGlobals.pushButtonMinusNumpad = self.ui.pushButtonMinusNumpad
        self.numpad_button_list.append(self.ui.pushButtonMinusNumpad)

        self.ui.pushButtonEnter.row = 2
        if AppGlobals.right_side_keyboard_visible:
            self.ui.pushButtonEnter.column = 12
        else:
            self.ui.pushButtonEnter.column = 6
        self.ui.pushButtonEnter.bg_color = self.c_ac_bg_color
        self.ui.pushButtonEnter.shift_text = "conv"
        self.ui.pushButtonEnter.ctrl_text = "DTS"
        self.ui.pushButtonEnter.ctrl_shift_text = "Last"
        self.ui.pushButtonEnter.base_operation = CalcOperations.calculate
        self.ui.pushButtonEnter.shift_operation = CalcOperations.unit_conversion
        self.ui.pushButtonEnter.ctrl_operation = CalcOperations.date_time_stamp
        self.ui.pushButtonEnter.ctrl_shift_operation = CalcOperations.calc_last_operation
        UiGlobals.pushButtonEnter = self.ui.pushButtonEnter
        self.leftside_button_list.append(self.ui.pushButtonEnter)

        self.ui.pushButtonEnterNumpad.row = 3
        self.ui.pushButtonEnterNumpad.column = 3
        self.ui.pushButtonEnterNumpad.bg_color = self.arithmetic_operation_color
        self.ui.pushButtonEnterNumpad.shift_text = "%"
        self.ui.pushButtonEnterNumpad.ctrl_text = "DTS"
        self.ui.pushButtonEnterNumpad.ctrl_shift_text = "Last"
        self.ui.pushButtonEnterNumpad.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonEnterNumpad.base_operation = CalcOperations.calculate
        self.ui.pushButtonEnterNumpad.shift_operation = CalcOperations.percent
        self.ui.pushButtonEnterNumpad.ctrl_operation = CalcOperations.date_time_stamp
        self.ui.pushButtonEnterNumpad.ctrl_shift_operation = CalcOperations.calc_last_operation
        UiGlobals.pushButtonEnterNumpad = self.ui.pushButtonEnterNumpad
        self.numpad_button_list.append(self.ui.pushButtonEnterNumpad)

        self.ui.pushButtonPlusNumpad.row = 1
        self.ui.pushButtonPlusNumpad.column = 3
        self.ui.pushButtonPlusNumpad.bg_color = self.arithmetic_operation_color
        self.ui.pushButtonPlusNumpad.shift_font = QFont("Times New Roman", 13)
        self.ui.pushButtonPlusNumpad.shift_highlight_font = QFont("Times New Roman", 13, QFont.Bold)
        self.ui.pushButtonPlusNumpad.shift_text = "π"
        self.ui.pushButtonPlusNumpad.ctrl_text = "M+"
        self.ui.pushButtonPlusNumpad.ctrl_shift_text = "DD"
        self.ui.pushButtonPlusNumpad.base_operation = CalcOperations.Plus
        self.ui.pushButtonPlusNumpad.shift_operation = CalcOperations.pi
        self.ui.pushButtonPlusNumpad.ctrl_operation = CalcOperations.M_plus
        self.ui.pushButtonPlusNumpad.ctrl_shift_operation = CalcOperations.convert_to_dms
        UiGlobals.pushButtonPlusNumpad = self.ui.pushButtonPlusNumpad
        self.numpad_button_list.append(self.ui.pushButtonPlusNumpad)

        self.ui.pushButtonMultiplyNumpad.row = 0
        self.ui.pushButtonMultiplyNumpad.column = 2
        self.ui.pushButtonMultiplyNumpad.bg_color = self.arithmetic_operation_color
        self.ui.pushButtonMultiplyNumpad.shift_text = "x^y"
        self.ui.pushButtonMultiplyNumpad.ctrl_text = "↔"
        self.ui.pushButtonMultiplyNumpad.ctrl_shift_text = "DMS"
        self.ui.pushButtonMultiplyNumpad.base_operation = CalcOperations.Multiply
        self.ui.pushButtonMultiplyNumpad.shift_operation = CalcOperations.pow
        self.ui.pushButtonMultiplyNumpad.ctrl_operation = CalcOperations.swap
        self.ui.pushButtonMultiplyNumpad.ctrl_shift_operation = CalcOperations.convert_to_dd
        UiGlobals.pushButtonMultiplyNumpad = self.ui.pushButtonMultiplyNumpad
        self.numpad_button_list.append(self.ui.pushButtonMultiplyNumpad)

        self.ui.pushButtonDivisionNumpad.row = 0
        self.ui.pushButtonDivisionNumpad.column = 1
        self.ui.pushButtonDivisionNumpad.bg_color = self.arithmetic_operation_color
        self.ui.pushButtonDivisionNumpad.shift_text = "log"
        self.ui.pushButtonDivisionNumpad.ctrl_text = "10^X"
        self.ui.pushButtonDivisionNumpad.ctrl_shift_text = "Mod"
        self.ui.pushButtonDivisionNumpad.shift_text_alignment = Qt.AlignLeft
        self.ui.pushButtonDivisionNumpad.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonDivisionNumpad.base_operation = CalcOperations.Division
        self.ui.pushButtonDivisionNumpad.shift_operation = CalcOperations.log
        self.ui.pushButtonDivisionNumpad.ctrl_operation = CalcOperations.ten_power_x
        self.ui.pushButtonDivisionNumpad.ctrl_shift_operation = CalcOperations.mod
        UiGlobals.pushButtonDivideNumpad = self.ui.pushButtonDivisionNumpad
        self.numpad_button_list.append(self.ui.pushButtonDivisionNumpad)

    def numbers_row_keyboard(self):
        self.ui.pushButton1.row = 0
        self.ui.pushButton1.column = 0
        self.ui.pushButton1.bg_color = self.number_key_color
        self.ui.pushButton1.shift_text = "n!"
        self.ui.pushButton1.ctrl_text = "DEG"
        self.ui.pushButton1.ctrl_shift_text = "DEG→"
        self.ui.pushButton1.base_operation = CalcOperations.number_1
        self.ui.pushButton1.shift_operation = CalcOperations.factorial
        self.ui.pushButton1.ctrl_operation = CalcOperations.trig_mode_deg
        self.ui.pushButton1.ctrl_shift_operation = CalcOperations.convert_from_deg
        UiGlobals.pushButton1 = self.ui.pushButton1
        self.leftside_button_list.append(self.ui.pushButton1)

        self.ui.pushButton2.row = 0
        self.ui.pushButton2.column = 1
        self.ui.pushButton2.bg_color = self.number_key_color
        self.ui.pushButton2.shift_text = "x²"
        self.ui.pushButton2.ctrl_text = "RAD"
        self.ui.pushButton2.ctrl_shift_text = "RAD→"
        self.ui.pushButton2.base_operation = CalcOperations.number_2
        self.ui.pushButton2.shift_operation = CalcOperations.square
        self.ui.pushButton2.ctrl_operation = CalcOperations.trig_mode_rad
        self.ui.pushButton2.ctrl_shift_operation = CalcOperations.convert_from_rad
        UiGlobals.pushButton2 = self.ui.pushButton2
        self.leftside_button_list.append(self.ui.pushButton2)

        self.ui.pushButton3.row = 0
        self.ui.pushButton3.column = 2
        self.ui.pushButton3.bg_color = self.number_key_color
        self.ui.pushButton3.shift_text = "x³"
        self.ui.pushButton3.ctrl_text = "GRA"
        self.ui.pushButton3.ctrl_shift_text = "GRA→"
        self.ui.pushButton3.base_operation = CalcOperations.number_3
        self.ui.pushButton3.shift_operation = CalcOperations.cube
        self.ui.pushButton3.ctrl_operation = CalcOperations.trig_mode_gra
        self.ui.pushButton3.ctrl_shift_operation = CalcOperations.convert_from_gra
        UiGlobals.pushButton3 = self.ui.pushButton3
        self.leftside_button_list.append(self.ui.pushButton3)

        self.ui.pushButton4.row = 0
        self.ui.pushButton4.column = 3
        self.ui.pushButton4.bg_color = self.number_key_color
        self.ui.pushButton4.shift_text = "+/-"
        self.ui.pushButton4.ctrl_text = "Rnd"
        self.ui.pushButton4.ctrl_shift_text = "Abs"
        self.ui.pushButton4.base_operation = CalcOperations.number_4
        self.ui.pushButton4.shift_operation = CalcOperations.sign_change
        self.ui.pushButton4.ctrl_operation = CalcOperations.round
        self.ui.pushButton4.ctrl_shift_operation = CalcOperations.abs
        UiGlobals.pushButton4 = self.ui.pushButton4
        self.leftside_button_list.append(self.ui.pushButton4)

        self.ui.pushButton5.row = 0
        self.ui.pushButton5.column = 4
        self.ui.pushButton5.bg_color = self.number_key_color
        self.ui.pushButton5.shift_text = "%"
        self.ui.pushButton5.ctrl_text = "nCr"
        self.ui.pushButton5.ctrl_shift_text = "Int"
        self.ui.pushButton5.base_operation = CalcOperations.number_5
        self.ui.pushButton5.shift_operation = CalcOperations.percent
        self.ui.pushButton5.ctrl_operation = CalcOperations.combination
        self.ui.pushButton5.ctrl_shift_operation = CalcOperations.int_part
        UiGlobals.pushButton5 = self.ui.pushButton5
        self.leftside_button_list.append(self.ui.pushButton5)

        self.ui.pushButton6.row = 0
        self.ui.pushButton6.column = 5
        self.ui.pushButton6.bg_color = self.number_key_color
        self.ui.pushButton6.shift_text = "↔"
        self.ui.pushButton6.ctrl_text = "X↔M"
        self.ui.pushButton6.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButton6.ctrl_shift_text = "Fpart"
        self.ui.pushButton6.base_operation = CalcOperations.number_6
        self.ui.pushButton6.shift_operation = CalcOperations.swap
        self.ui.pushButton6.ctrl_operation = CalcOperations.memory_swap
        self.ui.pushButton6.ctrl_shift_operation = CalcOperations.frac_part
        UiGlobals.pushButton6 = self.ui.pushButton6
        self.leftside_button_list.append(self.ui.pushButton6)

    def first_row_keyboard(self):
        self.ui.pushButtonQ.row = 1
        self.ui.pushButtonQ.column = 0.5
        self.ui.pushButtonQ.setText("1/x")
        self.ui.pushButtonQ.original_keyboard_text = "Q"
        self.ui.pushButtonQ.shift_text = "M+"
        self.ui.pushButtonQ.ctrl_text = "DD"
        self.ui.pushButtonQ.ctrl_shift_text = "Sci"
        self.ui.pushButtonQ.base_operation = CalcOperations.reciprocal
        self.ui.pushButtonQ.shift_operation = CalcOperations.M_plus
        self.ui.pushButtonQ.ctrl_operation = CalcOperations.convert_to_dms
        self.ui.pushButtonQ.ctrl_shift_operation = CalcOperations.calc_mode_scientific
        UiGlobals.pushButtonQ = self.ui.pushButtonQ
        self.leftside_button_list.append(self.ui.pushButtonQ)

        self.ui.pushButtonW.row = 1
        self.ui.pushButtonW.column = 1.5
        self.ui.pushButtonW.setText("x^y")
        self.ui.pushButtonW.original_keyboard_text = "W"
        self.ui.pushButtonW.shift_text = "DMS"
        self.ui.pushButtonW.shift_text_alignment = Qt.AlignHCenter
        self.ui.pushButtonW.ctrl_text = "nPr"
        self.ui.pushButtonW.ctrl_text_alignment = Qt.AlignHCenter
        self.ui.pushButtonW.ctrl_shift_text = "TAX-"
        self.ui.pushButtonW.base_operation = CalcOperations.pow
        self.ui.pushButtonW.shift_operation = CalcOperations.convert_to_dd
        self.ui.pushButtonW.ctrl_operation = CalcOperations.permutation
        self.ui.pushButtonW.ctrl_shift_operation = CalcOperations.tax_minus
        UiGlobals.pushButtonW = self.ui.pushButtonW
        self.leftside_button_list.append(self.ui.pushButtonW)

        self.ui.pushButtonE.row = 1
        self.ui.pushButtonE.column = 2.5
        # special key exponent have other bg color
        self.ui.pushButtonE.bg_color = self.number_key_color
        self.ui.pushButtonE.setText("EE")
        self.ui.pushButtonE.original_keyboard_text = "E"
        self.ui.pushButtonE.shift_text = "EE"
        self.ui.pushButtonE.ctrl_text = "Mod"
        self.ui.pushButtonE.ctrl_shift_text = "TAX+"
        self.ui.pushButtonE.base_operation = CalcOperations.exponent
        self.ui.pushButtonE.shift_operation = CalcOperations.exponent
        self.ui.pushButtonE.ctrl_operation = CalcOperations.mod
        self.ui.pushButtonE.ctrl_shift_operation = CalcOperations.tax_plus
        UiGlobals.pushButtonE = self.ui.pushButtonE
        self.leftside_button_list.append(self.ui.pushButtonE)

        self.ui.pushButtonR.row = 1
        self.ui.pushButtonR.column = 3.5
        self.ui.pushButtonR.setText("√")
        self.ui.pushButtonR.original_keyboard_text = "R"
        self.ui.pushButtonR.shift_text = "³√x"
        self.ui.pushButtonR.shift_text_alignment = Qt.AlignLeft
        self.ui.pushButtonR.ctrl_text = "RAN#"
        self.ui.pushButtonR.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonR.ctrl_shift_text = "DWord"
        self.ui.pushButtonR.base_operation = CalcOperations.sqrt
        self.ui.pushButtonR.shift_operation = CalcOperations.cube_root
        self.ui.pushButtonR.ctrl_operation = CalcOperations.random
        self.ui.pushButtonR.ctrl_shift_operation = CalcOperations.word_size_dword
        UiGlobals.pushButtonR = self.ui.pushButtonR
        self.leftside_button_list.append(self.ui.pushButtonR)

        self.ui.pushButtonT.row = 1
        self.ui.pushButtonT.column = 4.5
        self.ui.pushButtonT.setText("tan")
        self.ui.pushButtonT.original_keyboard_text = "T"
        self.ui.pushButtonT.shift_text = "tan⁻¹"
        self.ui.pushButtonT.shift_text_alignment = Qt.AlignLeft
        self.ui.pushButtonT.ctrl_text = "tanh"
        self.ui.pushButtonT.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonT.ctrl_shift_text = "artanh"
        self.ui.pushButtonT.base_operation = CalcOperations.tan
        self.ui.pushButtonT.shift_operation = CalcOperations.arctan
        self.ui.pushButtonT.ctrl_operation = CalcOperations.tanh
        self.ui.pushButtonT.ctrl_shift_operation = CalcOperations.artanh
        UiGlobals.pushButtonT = self.ui.pushButtonT
        self.leftside_button_list.append(self.ui.pushButtonT)

        self.ui.pushButtonZ.row = 1
        self.ui.pushButtonZ.column = 5.5
        self.ui.pushButtonZ.setText("⌫")
        self.ui.pushButtonZ.bg_color = self.c_ac_bg_color
        self.ui.pushButtonZ.original_keyboard_text = "Z"
        self.ui.pushButtonZ.shift_text = "M*"
        self.ui.pushButtonZ.ctrl_text = "Undo"
        self.ui.pushButtonZ.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonZ.ctrl_shift_text = "M/"
        self.ui.pushButtonZ.base_operation = CalcOperations.backspace
        self.ui.pushButtonZ.shift_operation = CalcOperations.M_multiply
        self.ui.pushButtonZ.ctrl_operation = CalcOperations.undo
        self.ui.pushButtonZ.ctrl_shift_operation = CalcOperations.M_division
        UiGlobals.pushButtonZ = self.ui.pushButtonZ
        self.leftside_button_list.append(self.ui.pushButtonZ)

    def second_row_keyboard(self):
        self.ui.pushButtonA.row = 2
        self.ui.pushButtonA.column = 1
        self.ui.pushButtonA.setText("AC")
        self.ui.pushButtonA.original_keyboard_text = "A"
        self.ui.pushButtonA.bg_color = self.c_ac_bg_color
        self.ui.pushButtonA.shift_text = "Format"
        self.ui.pushButtonA.ctrl_text = ""
        self.ui.pushButtonA.ctrl_shift_text = "All Bases"
        self.ui.pushButtonA.base_operation = CalcOperations.AC
        self.ui.pushButtonA.shift_operation = CalcOperations.numeric_format
        self.ui.pushButtonA.ctrl_operation = CalcOperations.numeric_format
        self.ui.pushButtonA.ctrl_shift_operation = CalcOperations.convert_to_bases
        UiGlobals.pushButtonA = self.ui.pushButtonA
        self.leftside_button_list.append(self.ui.pushButtonA)

        self.ui.pushButtonS.row = 2
        self.ui.pushButtonS.column = 2
        self.ui.pushButtonS.setText("sin")
        self.ui.pushButtonS.original_keyboard_text = "S"
        self.ui.pushButtonS.shift_text = "sin⁻¹"
        self.ui.pushButtonS.ctrl_text = "sinh"
        self.ui.pushButtonS.ctrl_shift_text = "arsinh"
        self.ui.pushButtonS.base_operation = CalcOperations.sin
        self.ui.pushButtonS.shift_operation = CalcOperations.arcsin
        self.ui.pushButtonS.ctrl_operation = CalcOperations.sinh
        self.ui.pushButtonS.ctrl_shift_operation = CalcOperations.arsinh
        UiGlobals.pushButtonS = self.ui.pushButtonS
        self.leftside_button_list.append(self.ui.pushButtonS)

        self.ui.pushButtonD.row = 2
        self.ui.pushButtonD.column = 3
        self.ui.pushButtonD.setText("cos")
        self.ui.pushButtonD.original_keyboard_text = "D"
        self.ui.pushButtonD.shift_text = "cos⁻¹"
        self.ui.pushButtonD.shift_text_alignment = Qt.AlignLeft
        self.ui.pushButtonD.ctrl_text = "cosh"
        self.ui.pushButtonD.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonD.ctrl_shift_text = "arcosh"
        self.ui.pushButtonD.base_operation = CalcOperations.cos
        self.ui.pushButtonD.shift_operation = CalcOperations.arccos
        self.ui.pushButtonD.ctrl_operation = CalcOperations.cosh
        self.ui.pushButtonD.ctrl_shift_operation = CalcOperations.arcosh
        UiGlobals.pushButtonD = self.ui.pushButtonD
        self.leftside_button_list.append(self.ui.pushButtonD)

        self.ui.pushButtonF.row = 2
        self.ui.pushButtonF.column = 4
        self.ui.pushButtonF.setText("ln")
        self.ui.pushButtonF.original_keyboard_text = "F"
        self.ui.pushButtonF.bg_color = self.home_row_color
        self.ui.pushButtonF.shift_text = "e^x"
        self.ui.pushButtonF.ctrl_shift_text = "logBase"
        self.ui.pushButtonF.base_operation = CalcOperations.ln
        self.ui.pushButtonF.shift_operation = CalcOperations.ex
        self.ui.pushButtonF.ctrl_operation = CalcOperations.ex
        self.ui.pushButtonF.ctrl_shift_operation = CalcOperations.log_base
        UiGlobals.pushButtonF = self.ui.pushButtonF
        self.leftside_button_list.append(self.ui.pushButtonF)

        self.ui.pushButtonG.row = 2
        self.ui.pushButtonG.column = 5
        self.ui.pushButtonG.setText("log")
        self.ui.pushButtonG.original_keyboard_text = "G"
        self.ui.pushButtonG.shift_text = "10^X"
        self.ui.pushButtonG.ctrl_text = "P→R"
        self.ui.pushButtonG.shift_font = self.font_long_names
        self.ui.pushButtonG.shift_text_alignment = Qt.AlignLeft
        self.ui.pushButtonG.ctrl_font = self.font_long_names
        self.ui.pushButtonG.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonG.ctrl_shift_text = "Complex"
        self.ui.pushButtonG.base_operation = CalcOperations.log
        self.ui.pushButtonG.shift_operation = CalcOperations.ten_power_x
        self.ui.pushButtonG.ctrl_operation = CalcOperations.polar_to_rectangular
        self.ui.pushButtonG.ctrl_shift_operation = CalcOperations.calc_mode_complex_numbers
        UiGlobals.pushButtonG = self.ui.pushButtonG
        self.leftside_button_list.append(self.ui.pushButtonG)

    def third_row_keyboard(self):
        self.ui.pushButtonY.row = 3
        self.ui.pushButtonY.column = 1.5
        self.ui.pushButtonY.setText("C")
        self.ui.pushButtonY.bg_color = self.c_ac_bg_color
        self.ui.pushButtonY.original_keyboard_text = "Y"
        self.ui.pushButtonY.shift_text = "M-"
        self.ui.pushButtonY.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonY.ctrl_text = "Redo"
        self.ui.pushButtonY.ctrl_shift_text = "Base-N"
        self.ui.pushButtonY.base_operation = CalcOperations.C
        self.ui.pushButtonY.shift_operation = CalcOperations.M_minus
        self.ui.pushButtonY.ctrl_operation = CalcOperations.redo
        self.ui.pushButtonY.ctrl_shift_operation = CalcOperations.calc_mode_base_n
        UiGlobals.pushButtonY = self.ui.pushButtonY
        self.leftside_button_list.append(self.ui.pushButtonY)

        self.ui.pushButtonX.row = 3
        self.ui.pushButtonX.column = 2.5
        self.ui.pushButtonX.setText("4th")
        self.ui.pushButtonX.original_keyboard_text = "X"
        self.ui.pushButtonX.bg_color = self.second_function_bg_color
        self.ui.pushButtonX.shift_text = "0x"
        self.ui.pushButtonX.ctrl_text = "Cut"
        self.ui.pushButtonX.ctrl_shift_text = "Hex"
        self.ui.pushButtonX.base_operation = CalcOperations.ctrl_shift_hold
        self.ui.pushButtonX.shift_operation = CalcOperations.convert_from_hexadecimal
        self.ui.pushButtonX.ctrl_operation = CalcOperations.cut_to_clipboard
        self.ui.pushButtonX.ctrl_shift_operation = CalcOperations.number_base_hexadecimal
        UiGlobals.pushButtonX = self.ui.pushButtonX
        self.leftside_button_list.append(self.ui.pushButtonX)

        self.ui.pushButtonC.row = 3
        self.ui.pushButtonC.column = 3.5
        self.ui.pushButtonC.setText("3rd")
        self.ui.pushButtonC.original_keyboard_text = "C"
        self.ui.pushButtonC.bg_color = self.second_function_bg_color
        self.ui.pushButtonC.shift_text = "MS"
        self.ui.pushButtonC.ctrl_text = "Copy"
        self.ui.pushButtonC.ctrl_shift_text = "Dec"
        self.ui.pushButtonC.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonC.base_operation = CalcOperations.ctrl_hold
        self.ui.pushButtonC.shift_operation = CalcOperations.MS
        self.ui.pushButtonC.ctrl_operation = CalcOperations.copy_to_clipboard
        self.ui.pushButtonC.ctrl_shift_operation = CalcOperations.number_base_decimal
        UiGlobals.pushButtonC = self.ui.pushButtonC
        self.leftside_button_list.append(self.ui.pushButtonC)

        self.ui.pushButtonV.row = 3
        self.ui.pushButtonV.column = 4.5
        self.ui.pushButtonV.setText("2nd")
        self.ui.pushButtonV.original_keyboard_text = "V"
        self.ui.pushButtonV.bg_color = self.second_function_bg_color
        self.ui.pushButtonV.shift_text = "MR"
        self.ui.pushButtonV.ctrl_text = "Paste"
        self.ui.pushButtonV.ctrl_shift_text = "0o"
        self.ui.pushButtonV.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonV.ctrl_font = self.font_long_names
        self.ui.pushButtonV.base_operation = CalcOperations.shift_hold
        self.ui.pushButtonV.shift_operation = CalcOperations.MR
        self.ui.pushButtonV.ctrl_operation = CalcOperations.paste_from_clipboard
        self.ui.pushButtonV.ctrl_shift_operation = CalcOperations.convert_from_octal
        UiGlobals.pushButtonV = self.ui.pushButtonV
        self.leftside_button_list.append(self.ui.pushButtonV)

        self.ui.pushButtonB.row = 3
        self.ui.pushButtonB.column = 5.5
        self.ui.pushButtonB.text_highlight_font = QFont("Times New Roman", 14, QFont.Bold)
        self.ui.pushButtonB.text_font = QFont("Times New Roman", 14)
        self.ui.pushButtonB.setText("π")
        self.ui.pushButtonB.original_keyboard_text = "B"
        self.ui.pushButtonB.shift_text = "0b"
        self.ui.pushButtonB.ctrl_text = "R→P"
        self.ui.pushButtonB.ctrl_shift_text = "Bin"
        self.ui.pushButtonB.ctrl_font = self.font_long_names
        self.ui.pushButtonB.ctrl_text_alignment = Qt.AlignRight
        self.ui.pushButtonB.base_operation = CalcOperations.pi
        self.ui.pushButtonB.shift_operation = CalcOperations.convert_from_binary
        self.ui.pushButtonB.ctrl_operation = CalcOperations.rectangular_to_polar
        self.ui.pushButtonB.ctrl_shift_operation = CalcOperations.number_base_binary
        UiGlobals.pushButtonB = self.ui.pushButtonB
        self.leftside_button_list.append(self.ui.pushButtonB)

    def convert_from_binary(self):
        AppGlobals.input_box.exec_from_binary()

    def convert_from_octal(self):
        AppGlobals.input_box.exec_from_octal()

    def convert_from_decimal(self):
        AppGlobals.input_box.exec_from_decimal()

    def convert_from_hexadecimal(self):
        AppGlobals.input_box.exec_from_hexadecimal()

    def unit_conversion(self):
        AppGlobals.input_box.exec_unit_conversion()

    def dms_to_dd(self):
        AppGlobals.input_box.exec_convert_to_dd()

    def paste_item_to_calculator(self):
        AppGlobals.input_box.setFocus()
        AppGlobals.input_box.selectAll()    

    def action_paste_to_imag_part(self, item):     
        if not item:
            return

        if AppGlobals.calc_mode is not CalcMode.complex_numbers:
            self.statusbar_free_message("Only in Complex Numbers Mode")
            return
        
        val = item.data(Qt.UserRole)
        text = item.data(Qt.DisplayRole)
        if val:
            if isinstance(val, NumericCellValue):
                AppGlobals.input_imag_box.setText(AppGlobals.to_normal_string(val.value()))
            elif isinstance(val, IntegerCellValue):
                AppGlobals.input_imag_box.setText(AppGlobals.to_normal_string(int(val.value())))
            else:
                AppGlobals.input_imag_box.setText(text)
        else:
            AppGlobals.input_imag_box.setText(item.text())
        AppGlobals.input_imag_box.setFocus()
        AppGlobals.input_imag_box.selectAll()    

    def generate_json_from_leftside_buttons(self):
        import json
        import copy
        
        # 1. Das exakte Standard-104-Tasten-Layout als unberührte Basis (Deep Copy)
        rows_base = [
            # Reihe 0: Funktionstasten (bleibt komplett unverändert)
            [
                "Esc", {"x": 1}, "F1", "F2", "F3", "F4", 
                {"x": 0.5}, "F5", "F6", "F7", "F8", 
                {"x": 0.5}, "F9", "F10", "F11", "F12", 
                {"x": 0.25}, "PrtSc", "Scroll Lock", "Pause\nBreak"
            ],
            
            # Reihe 1: Zahlenreihe
            [
                {"y": 0.5}, "~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", 
                "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "_\n-", "+\n=", 
                {"w": 2}, "Backspace", {"x": 0.25}, "Insert", "Home", "PgUp", 
                {"x": 0.25}, "Num Lock", "/", "*", "-"
            ],
            
            # Reihe 2: Tab-Reihe
            [
                {"w": 1.5}, "Tab", "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", 
                "{\n[", "}\n]", {"w": 1.5}, "|\n\\", 
                {"x": 0.25}, "Delete", "End", "PgDn", 
                {"x": 0.25}, "7\nHome", "8\n↑", "9\nPgUp", {"h": 2}, "+"
            ],
            
            # Reihe 3: Caps Lock / A / etc.
            [
                {"w": 1.75}, "Caps Lock", "A", "S", "D", "F", "G", "H", "J", "K", "L", 
                ":\n;", "\"\n'", {"w": 2.25}, "Enter", 
                {"x": 3.5}, "4\n←", "5", "6\n→"
            ],
            
            # Reihe 4: Shift-Reihe
            [
                {"w": 2.25}, "Shift", "Z", "X", "C", "V", "B", "N", "M", 
                "<\n,", ">\n.", "?\n/", {"w": 2.75}, "Shift", 
                {"x": 1.25}, "↑", 
                {"x": 1.25}, "1\nEnd", "2\n↓", "3\nPgDn", {"h": 2}, "Enter"
            ],
            
            # Reihe 5: Unterste Reihe
            [
                {"w": 1.25}, "Ctrl", {"w": 1.25}, "Win", {"w": 1.25}, "Alt", 
                {"a": 0, "w": 6.25}, "", 
                {"a": 4, "w": 1.25}, "Alt", {"w": 1.25}, "Win", {"w": 1.25}, "Menu", 
                {"w": 1.25}, "Ctrl", {"x": 0.25}, "←", "↓", "→", 
                {"x": 0.25, "w": 2}, "0\nIns", ".\nDel"
            ]
        ]
        
        layout = copy.deepcopy(rows_base)

        # Hilfsfunktion zum Sammeln und Verarbeiten einer Button-Liste
        def collect_buttons(button_list, is_numpad=False):
            buttons_by_row = {}
            for btn in button_list:
                r = getattr(btn, 'row', None)
                c = getattr(btn, 'column', None)
                
                if r is not None and c is not None:
                    target_r = r + 1  # Um 1 verschoben, damit Reihe 0 (Funktionstasten) frei bleibt
                    
                    # Unterste Reihe (Leertasten-Reihe, target_r == 5) für Leftside überspringen
                    if not is_numpad and target_r == 5:
                        continue
                        
                    if target_r < len(layout):
                        raw_text = getattr(btn, 'text', '')
                        base_text = raw_text() if callable(raw_text) else str(raw_text)
                        
                        if not base_text or "method text" in base_text:
                            base_text = getattr(btn, 'original_keyboard_text', '')

                        shift_text = getattr(btn, 'shift_text', '')
                        ctrl_shift_text = getattr(btn, 'ctrl_shift_text', '')
                        orig_text = getattr(btn, 'original_keyboard_text', '')

                        button_text = f"{shift_text}\n\n\n{orig_text}\n{ctrl_shift_text}\n\n\n\n\n{base_text}"

                        if target_r not in buttons_by_row:
                            buttons_by_row[target_r] = []
                        
                        int_c = int(c)
                        col_idx = int_c

                        style = {
                            "ta": "#000000\n#000000\n#000000\n#000000\n#000000\n#000000\n#000000\n#000000\n#000000\n#0000ff",
                            "fa": [0, 0, 0, 0, 0, 0, 0, 0, 0, 4]
                        }
                        if not is_numpad and target_r == 4 and col_idx == 0:
                            style["w"] = 2.25

                        buttons_by_row[target_r].append((col_idx, style, button_text, is_numpad))
            return buttons_by_row

        # 2. Sammle Tasten von beiden Listen
        all_buttons_by_row = {}
        left_dict = collect_buttons(getattr(self, 'leftside_button_list', []), is_numpad=False)
        numpad_dict = collect_buttons(getattr(self, 'numpad_button_list', []), is_numpad=True)

        for d in [left_dict, numpad_dict]:
            for r_idx, btn_list in d.items():
                if r_idx not in all_buttons_by_row:
                    all_buttons_by_row[r_idx] = []
                all_buttons_by_row[r_idx].extend(btn_list)

        # 3. Integriere die Tasten in die Reihen
        for r_idx, btn_list in all_buttons_by_row.items():
            row = layout[r_idx]
            
            leading_items = []
            keys_start_idx = 0
            for idx, item in enumerate(row):
                if isinstance(item, dict) and "y" in item:
                    leading_items.append(item)
                else:
                    keys_start_idx = idx
                    break
            
            actual_keys = row[keys_start_idx:]
            
            parsed_keys = []
            i = 0
            while i < len(actual_keys):
                item = actual_keys[i]
                if isinstance(item, dict):
                    if i + 1 < len(actual_keys):
                        parsed_keys.append((item, actual_keys[i+1]))
                        i += 2
                    else:
                        i += 1
                else:
                    parsed_keys.append(({"ta": "#000000"}, item))
                    i += 1
            
            # Finde den exakten Start-Index des Zehnerblocks (Numpad) rechts
            numpad_start_idx = len(parsed_keys) - 4
            for idx, (st, txt) in enumerate(parsed_keys):
                if txt in ["Num Lock", "7\nHome", "4\n←", "1\nEnd", "0\nIns"]:
                    numpad_start_idx = idx
                    break

            # Verarbeite jede Taste für diese Reihe
            for c_val, style_dict, text_str, is_np in btn_list:
                if is_np:
                    # Spezielles Mapping für den Numpad-Bereich, damit die Spalten korrekt aufgereiht sind
                    int_c = numpad_start_idx + int(c_val)
                else:
                    if r_idx in [3, 4]:
                        int_c = int(c_val)
                    else:
                        int_c = int(c_val) + 1

                if 0 <= int_c < len(parsed_keys):
                    parsed_keys[int_c] = (style_dict, text_str)
            
            new_row = list(leading_items)
            for style, txt in parsed_keys:
                if style is not None:
                    new_row.append(style)
                new_row.append(txt)
                
            layout[r_idx] = new_row

        # 4. JSON zurückgeben
        return json.dumps(layout, ensure_ascii=False, indent=2)

    def arrange_keyboard(self):
        for button in self.leftside_button_list:
            self.button_list.append(button)
            if button.row != -1 and button.column != -1:
                button.move(button.column * AppGlobals.keyboard_grid_width, button.y())
                button.move(button.x(), button.row * AppGlobals.keyboard_grid_height)
                button.setFixedWidth(button.norm_width * AppGlobals.pushbutton_width)
                button.setFixedHeight(AppGlobals.pushbutton_height)

        for button in self.numpad_button_list:
            self.button_list.append(button)
            if button.row != -1 and button.column != -1:
                offset = AppGlobals.numpad_start_column * AppGlobals.keyboard_grid_width
                button.move(offset + button.column * AppGlobals.numpad_button_width, button.y())
                button.move(button.x(), button.row * AppGlobals.keyboard_grid_height)
                button.setFixedWidth(button.norm_width * AppGlobals.numpad_button_width)
                button.setFixedHeight(AppGlobals.pushbutton_height)

        self.ui.pushButtonPlusNumpad.setFixedHeight(AppGlobals.numpad_enter_height)
        self.ui.pushButtonEnterNumpad.setFixedHeight(AppGlobals.numpad_enter_height)
        self.ui.leftSideFrame.setFixedWidth(self.ui.pushButtonBackspace.x() + self.ui.pushButtonBackspace.width() - self.ui.pushButton1.x())
        self.ui.numpadFrame.setFixedWidth(self.ui.pushButtonMinusNumpad.x() + self.ui.pushButtonMinusNumpad.width())

        # for debug
        if False:
            self.check_double_operations()

        # JSON generieren
        if False:
            json_result = self.generate_json_from_leftside_buttons()
            print(json_result)

    def map_to_preselect(self):
        self.map_preselect = {
            30: self.ui.pushButton1, 31: self.ui.pushButton2, 32: self.ui.pushButton3, 33: self.ui.pushButton4,
            34: self.ui.pushButton5, 35: self.ui.pushButton6, 42: self.ui.pushButtonBackspace,
            20: self.ui.pushButtonQ, 26: self.ui.pushButtonW, 8: self.ui.pushButtonE, 21: self.ui.pushButtonR, 23: self.ui.pushButtonT, 28: self.ui.pushButtonZ,
            4: self.ui.pushButtonA, 22: self.ui.pushButtonS, 7: self.ui.pushButtonD, 9: self.ui.pushButtonF, 10: self.ui.pushButtonG, 40: self.ui.pushButtonEnter,
            29: self.ui.pushButtonY, 27: self.ui.pushButtonX, 6: self.ui.pushButtonC, 25: self.ui.pushButtonV, 5: self.ui.pushButtonB,
            44: self.ui.pushButtonSpace,

            84: self.ui.pushButtonDivisionNumpad, 85: self.ui.pushButtonMultiplyNumpad, 86: self.ui.pushButtonMinusNumpad,
            95: self.ui.pushButton7numpad, 96: self.ui.pushButton8numpad, 97: self.ui.pushButton9numpad, 87: self.ui.pushButtonPlusNumpad,
            92: self.ui.pushButton4numpad, 93: self.ui.pushButton5numpad, 94: self.ui.pushButton6numpad,
            89: self.ui.pushButton1numpad, 90: self.ui.pushButton2numpad, 91: self.ui.pushButton3numpad, 88: self.ui.pushButtonEnterNumpad,
            98: self.ui.pushButton0numpad, 99: self.ui.pushButtonCommaNumpad
        }

    def sinh(self):
        AppGlobals.input_box.exec_sinh()

    def cosh(self):
        AppGlobals.input_box.exec_cosh()

    def tanh(self):
        AppGlobals.input_box.exec_tanh()

    def arsinh(self):
        AppGlobals.input_box.exec_arsinh()

    def arcosh(self):
        AppGlobals.input_box.exec_arcosh()

    def artanh(self):
        AppGlobals.input_box.exec_artanh()

    def rectangular_to_polar(self):
        AppGlobals.input_box.exec_rectangular_to_polar()

    def polar_to_rectangular(self):
        AppGlobals.input_box.exec_polar_to_rectangular()
    
    def combination(self):
        AppGlobals.input_box.exec_combination()

    def ratio_c(self):
        AppGlobals.input_box.exec_ratio_c()

    def ratio_d(self):
        AppGlobals.input_box.exec_ratio_d()

    def permutation(self):
        AppGlobals.input_box.exec_permutation()

    def options(self):
        dialog = OptionsDialog(self)
        dialog.ui.timestampCheckBox.setChecked(AppGlobals.timestamp_at_start)
        dialog.ui.copyCheckBox.setChecked(AppGlobals.copy_to_clipboard_replace)
        dialog.ui.pasteCheckBox.setChecked(AppGlobals.paste_from_clipboard_replace)
        dialog.ui.inputReplacePointcheckBox.setChecked(AppGlobals.input_replace_decimal_separator)
        dialog.ui.NumlockACcheckBox.setChecked(AppGlobals.numlock_ac)
        dialog.ui.convertAngleCheckBox.setChecked(AppGlobals.convert_angle_on_unit_change)
        dialog.ui.showBinaryValueCheckBox.setChecked(AppGlobals.show_binary_value)
        dialog.ui.showOctalValueCheckBox.setChecked(AppGlobals.show_octal_value)
        dialog.ui.showDecimalValueCheckBox.setChecked(AppGlobals.show_decimal_value)
        dialog.ui.showHexValueCheckBox.setChecked(AppGlobals.show_hex_value)
        dialog.ui.showWordSizeCheckBox.setChecked(AppGlobals.show_word_size)
        dialog.ui.showLeftsideKeyboardCheckBox.setChecked(AppGlobals.show_left_side_keyboard)
        dialog.ui.showNumpadCheckBox.setChecked(AppGlobals.show_numpad)

        if dialog.exec():
            AppGlobals.timestamp_at_start = dialog.ui.timestampCheckBox.isChecked()
            AppGlobals.copy_to_clipboard_replace = dialog.ui.copyCheckBox.isChecked()
            AppGlobals.paste_from_clipboard_replace = dialog.ui.pasteCheckBox.isChecked()
            AppGlobals.input_replace_decimal_separator = dialog.ui.inputReplacePointcheckBox.isChecked()
            AppGlobals.numlock_ac = dialog.ui.NumlockACcheckBox.isChecked()
            AppGlobals.convert_angle_on_unit_change = dialog.ui.convertAngleCheckBox.isChecked()
            AppGlobals.show_binary_value = dialog.ui.showBinaryValueCheckBox.isChecked()
            AppGlobals.show_octal_value = dialog.ui.showOctalValueCheckBox.isChecked()
            AppGlobals.show_decimal_value = dialog.ui.showDecimalValueCheckBox.isChecked()
            AppGlobals.show_hex_value = dialog.ui.showHexValueCheckBox.isChecked()
            AppGlobals.show_word_size = dialog.ui.showWordSizeCheckBox.isChecked()
            AppGlobals.show_left_side_keyboard = dialog.ui.showLeftsideKeyboardCheckBox.isChecked()
            AppGlobals.show_numpad = dialog.ui.showNumpadCheckBox.isChecked()
            self.update_numpad_position()

    def tools_settings(self):
        dialog = SettingsDialog(self)
        dialog.ui.taxRateLineEdit.setText(AppGlobals.to_normal_string(AppGlobals.tax_rate))

        if dialog.exec():
            val, ok = AppGlobals.toDouble(dialog.ui.taxRateLineEdit.text())
            if ok:
                AppGlobals.tax_rate = val

    def square(self):
        AppGlobals.input_box.exec_square()

    def cube(self):
        AppGlobals.input_box.exec_cube()

    def fourth_power(self):
        AppGlobals.input_box.exec_fourth_power()

    def right_side_keyboard(self):
        self.numbers_row_right_side()
        self.first_row_right_side()
        self.second_row_right_side()
        self.third_row_right_side()

    def numbers_row_right_side(self):
        self.ui.pushButton7.row = 0
        self.ui.pushButton7.column = 6
        self.ui.pushButton7.bg_color = self.number_key_color
        self.ui.pushButton7.shift_text = "/"
        self.ui.pushButton7.base_operation = CalcOperations.number_7
        self.ui.pushButton7.shift_operation = CalcOperations.Division
        self.ui.pushButton7.ctrl_operation = CalcOperations.Division
        self.add_to_rightside_list(self.ui.pushButton7)

        self.ui.pushButton8.row = 0
        self.ui.pushButton8.column = 7
        self.ui.pushButton8.bg_color = self.number_key_color
        self.ui.pushButton8.shift_text = "("
        self.ui.pushButton8.base_operation = CalcOperations.number_8
        self.ui.pushButton8.shift_operation = CalcOperations.opening_bracket
        self.ui.pushButton8.ctrl_operation = CalcOperations.opening_bracket
        self.add_to_rightside_list(self.ui.pushButton8)

        self.ui.pushButton9.row = 0
        self.ui.pushButton9.column = 8
        self.ui.pushButton9.bg_color = self.number_key_color
        self.ui.pushButton9.shift_text = ")"
        self.ui.pushButton9.base_operation = CalcOperations.number_9
        self.ui.pushButton9.shift_operation = CalcOperations.closing_bracket
        self.ui.pushButton9.ctrl_operation = CalcOperations.closing_bracket
        self.add_to_rightside_list(self.ui.pushButton9)

        self.ui.pushButton0.row = 0
        self.ui.pushButton0.column = 9
        self.ui.pushButton0.bg_color = self.number_key_color
        self.ui.pushButton0.shift_text = "="
        self.ui.pushButton0.base_operation = CalcOperations.number_0
        self.ui.pushButton0.shift_operation = CalcOperations.calculate
        self.ui.pushButton0.ctrl_operation = CalcOperations.calculate
        self.add_to_rightside_list(self.ui.pushButton0)

        self.ui.pushButtonSsharp.row = 0
        self.ui.pushButtonSsharp.column = 10
        self.ui.pushButtonSsharp.setText("")
        self.ui.pushButtonSsharp.original_keyboard_text = "ß"
        self.ui.pushButtonSsharp.shift_text = ""
        self.add_to_rightside_list(self.ui.pushButtonSsharp)
        
        self.ui.pushButtonAcute.row = 0
        self.ui.pushButtonAcute.column = 11
        self.ui.pushButtonAcute.setText("")
        self.ui.pushButtonAcute.original_keyboard_text = "´"
        self.ui.pushButtonAcute.shift_text = ""
        self.add_to_rightside_list(self.ui.pushButtonAcute)

    def first_row_right_side(self):
        self.ui.pushButtonU.row = 1
        self.ui.pushButtonU.column = 6.5
        self.ui.pushButtonU.setText("")
        self.ui.pushButtonU.original_keyboard_text = "U"
        self.add_to_rightside_list(self.ui.pushButtonU)

        self.ui.pushButtonI.row = 1
        self.ui.pushButtonI.column = 7.5
        self.ui.pushButtonI.setText("")
        self.ui.pushButtonI.original_keyboard_text = "I"
        self.add_to_rightside_list(self.ui.pushButtonI)

        self.ui.pushButtonO.row = 1
        self.ui.pushButtonO.column = 8.5
        self.ui.pushButtonO.setText("")
        self.ui.pushButtonO.original_keyboard_text = "O"
        self.add_to_rightside_list(self.ui.pushButtonO)

        self.ui.pushButtonP.row = 1
        self.ui.pushButtonP.column = 9.5
        self.ui.pushButtonP.setText("")
        self.ui.pushButtonP.original_keyboard_text = "P"
        self.add_to_rightside_list(self.ui.pushButtonP)

        self.ui.pushButtonUdiaeresis.row = 1
        self.ui.pushButtonUdiaeresis.column = 10.5
        self.ui.pushButtonUdiaeresis.setText("")
        self.ui.pushButtonUdiaeresis.original_keyboard_text = "Ü"
        self.add_to_rightside_list(self.ui.pushButtonUdiaeresis)

        self.ui.pushButtonPlus.row = 1
        self.ui.pushButtonPlus.column = 11.5
        self.ui.pushButtonPlus.setText("+")
        self.ui.pushButtonPlus.shift_text = "*"
        self.ui.pushButtonPlus.ctrl_text = "*"
        self.ui.pushButtonPlus.base_operation = CalcOperations.Plus
        self.ui.pushButtonPlus.shift_operation = CalcOperations.Multiply
        self.ui.pushButtonPlus.ctrl_operation = CalcOperations.Multiply
        self.add_to_rightside_list(self.ui.pushButtonPlus)

    def second_row_right_side(self):
        self.ui.pushButtonH.row = 2
        self.ui.pushButtonH.column = 6
        self.ui.pushButtonH.setText("")
        self.ui.pushButtonH.original_keyboard_text = "H"
        self.add_to_rightside_list(self.ui.pushButtonH)

        self.ui.pushButtonJ.row = 2
        self.ui.pushButtonJ.column = 7
        self.ui.pushButtonJ.setText("")
        self.ui.pushButtonJ.original_keyboard_text = "J"
        self.add_to_rightside_list(self.ui.pushButtonJ)

        self.ui.pushButtonK.row = 2
        self.ui.pushButtonK.column = 8
        self.ui.pushButtonK.setText("")
        self.ui.pushButtonK.original_keyboard_text = "K"
        self.add_to_rightside_list(self.ui.pushButtonK)

        self.ui.pushButtonL.row = 2
        self.ui.pushButtonL.column = 9
        self.ui.pushButtonL.setText("")
        self.ui.pushButtonL.original_keyboard_text = "L"
        self.add_to_rightside_list(self.ui.pushButtonL)

        self.ui.pushButtonOdiaeresis.row = 2
        self.ui.pushButtonOdiaeresis.column = 10
        self.ui.pushButtonOdiaeresis.setText("")
        self.ui.pushButtonOdiaeresis.original_keyboard_text = "Ö"
        self.add_to_rightside_list(self.ui.pushButtonOdiaeresis)
        
        self.ui.pushButtonAdiaeresis.row = 2
        self.ui.pushButtonAdiaeresis.column = 11
        self.ui.pushButtonAdiaeresis.setText("")
        self.ui.pushButtonAdiaeresis.original_keyboard_text = "Ä"
        self.add_to_rightside_list(self.ui.pushButtonAdiaeresis)

    def third_row_right_side(self):
        self.ui.pushButtonN.row = 3
        self.ui.pushButtonN.column = 6.5
        self.ui.pushButtonN.setText("")
        self.ui.pushButtonN.original_keyboard_text = "N"
        self.add_to_rightside_list(self.ui.pushButtonN)

        self.ui.pushButtonM.row = 3
        self.ui.pushButtonM.column = 7.5
        self.ui.pushButtonM.setText("")
        self.ui.pushButtonM.original_keyboard_text = "M"
        self.add_to_rightside_list(self.ui.pushButtonM)

        self.ui.pushButtonComma.row = 3
        self.ui.pushButtonComma.column = 8.5
        self.ui.pushButtonComma.setText(",")
        self.ui.pushButtonComma.base_operation = CalcOperations.comma
        self.ui.pushButtonComma.shift_operation = CalcOperations.comma
        self.ui.pushButtonComma.ctrl_operation = CalcOperations.comma
        self.add_to_rightside_list(self.ui.pushButtonComma)

        self.ui.pushButtonPeriod.row = 3
        self.ui.pushButtonPeriod.column = 9.5
        self.ui.pushButtonPeriod.setText("")
        self.ui.pushButtonPeriod.original_keyboard_text = "."
        self.add_to_rightside_list(self.ui.pushButtonPeriod)

        self.ui.pushButtonMinus.row = 3
        self.ui.pushButtonMinus.column = 10.5
        self.ui.pushButtonMinus.setText("-")
        self.ui.pushButtonMinus.shift_text = "(-)"
        self.ui.pushButtonMinus.ctrl_text = "(-)"
        self.ui.pushButtonMinus.original_keyboard_text = "."
        self.ui.pushButtonMinus.base_operation = CalcOperations.Minus
        self.ui.pushButtonMinus.shift_operation = CalcOperations.insert_minus
        self.ui.pushButtonMinus.ctrl_operation = CalcOperations.insert_minus
        self.add_to_rightside_list(self.ui.pushButtonMinus)

    def add_to_rightside_list(self, key_button):
        if AppGlobals.right_side_keyboard_visible:
            self.leftside_button_list.append(key_button)
        else:
            key_button.hide()

    def check_double_operations(self):
        # for debugging
        operations = []
        counter = 1
        
        print("Left side keyboard DUPLICATES")
        for button in self.leftside_button_list:
            if (button.base_operation in operations) and (button.base_operation is not CalcOperations.nop):
                print(f"{counter}. Duplicate found in base operation: {button.text()}, {button.base_operation}")
                counter = counter + 1
            else:
                operations.append(button.base_operation)

        for button in self.leftside_button_list:
            if (button.shift_operation in operations) and (button.shift_operation is not CalcOperations.nop):
                print(f"{counter}. Duplicate found in shift operation: {button.text()}, {button.shift_operation}")
                counter = counter + 1
            else:
                operations.append(button.shift_operation)

        for button in self.leftside_button_list:
            if (button.ctrl_operation in operations) and (button.ctrl_operation is not CalcOperations.nop):
                print(f"{counter}. Duplication found in ctrl operations: {button.text()}, {button.ctrl_operation}")
                counter = counter + 1
            else:
                operations.append(button.ctrl_operation)

        for button in self.leftside_button_list:
            if (button.ctrl_shift_operation in operations) and (button.ctrl_shift_operation is not CalcOperations.nop):
                print(f"{counter}. Duplication found in ctrl+shift operations: {button.text()}, {button.ctrl_shift_operation}")
                counter = counter + 1
            else:
                operations.append(button.ctrl_shift_operation)

        print("Numpad keyboard DUPLICATES")
        operations = []
        for button in self.numpad_button_list:
            if button.base_operation in operations:
                print(f"Duplicate found in base operation: {button.text()}, {button.base_operation}")
            else:
                operations.append(button.base_operation)

            if button.shift_operation in operations:
                print(f"Duplicate found in shift operation: {button.text()}, {button.shift_operation}")
            else:
                operations.append(button.shift_operation)

            if button.ctrl_operation in operations:
                print(f"Duplication found in ctrl operations: {button.text()}, {button.ctrl_operation}")
            else:
                operations.append(button.ctrl_operation)

        # 1. Get all expected operations from the Enum
        all_operations = set(CalcOperations)

        # 2. Extract used operations from the button list
        used_operations = {button.base_operation for button in self.leftside_button_list if button.base_operation}
        used_shift_operations = {button.shift_operation for button in self.leftside_button_list if button.shift_operation}
        used_ctrl_operations = {button.ctrl_operation for button in self.leftside_button_list if button.ctrl_operation}
        used_ctrl_shift_operations = {button.ctrl_shift_operation for button in self.leftside_button_list if button.ctrl_shift_operation}

        # 3. Calculate missing operations using set difference
        missing_operations = all_operations - used_operations - used_shift_operations - used_ctrl_operations - used_ctrl_shift_operations

        if missing_operations:
            print("Missing operations in button list:")
            for op in missing_operations:
                print(f" - {op.name}")
        else:
            print("All operations are present!")

    def linear_from_two_points(self):
        AppGlobals.input_box.exec_linear_func_two_points()

    def calculate_y_from_linear(self):
        AppGlobals.input_box.exec_calculate_y_from_linear_func()

    def quadratic_equation(self):
        AppGlobals.input_box.exec_quadratic_equation()

    def linear_system_two_equations(self):
        AppGlobals.input_box.exec_linear_system_two_equations()

    def log_base(self):
        AppGlobals.input_box.exec_log_base()

    def awg_to_mm2(self):
        AppGlobals.input_box.exec_awg_to_mm2()

    def mm2_to_awg(self):
        AppGlobals.input_box.exec_mm2_to_awg()

    def simple_interest(self):
        AppGlobals.input_box.button_clicked(CalcOperations.simple_interest)

    def compound_interest(self):
        AppGlobals.input_box.button_clicked(CalcOperations.compound_interest)

    def amortization(self):
        AppGlobals.input_box.button_clicked(CalcOperations.amortization)

    def bin_label_clicked(self):
        AppGlobals.input_box.exec_from_binary()

    def oct_label_clicked(self):
        AppGlobals.input_box.exec_from_octal()

    def dec_label_clicked(self):
        AppGlobals.input_box.exec_from_decimal()

    def hex_label_clicked(self):
        AppGlobals.input_box.exec_from_hexadecimal()

    def complex_number_form_label_clicked(self):
        if AppGlobals.complex_number_form is ComplexNumberForm.rectangular:
            AppGlobals.input_box.button_clicked(CalcOperations.polar_form_complex_number)
        else:
            AppGlobals.input_box.button_clicked(CalcOperations.rectangular_form_complex_number)

    def calc_mode_label_clicked(self):
        calc_mode = AppGlobals.calc_mode.next()
        match calc_mode:
            case CalcMode.base_n:
                AppGlobals.input_box.button_clicked(CalcOperations.calc_mode_base_n)
            case CalcMode.complex_numbers:
                AppGlobals.input_box.button_clicked(CalcOperations.calc_mode_complex_numbers)
            case _:
                AppGlobals.input_box.button_clicked(CalcOperations.calc_mode_scientific)
        if AppGlobals.calc_mode is not CalcMode.complex_numbers:
            AppGlobals.input_box.setFocus()
            AppGlobals.input_box.selectAll()
        AppGlobals.input_box.update_bg_color()
        AppGlobals.input_imag_box.update_bg_color()

    def init_keyboard(self):
        # get the original bg color e. g. from button S
        self.button_orig_bg_color = self.ui.pushButtonS.bg_color

        # set for all buttons on the left side the original bg color
        for button in self.leftside_button_list:
            button.bg_color = self.button_orig_bg_color

        self.numpad_keys()
        self.numbers_row_keyboard()
        self.first_row_keyboard()
        self.second_row_keyboard()
        self.third_row_keyboard()
        self.right_side_keyboard()

    def eventFilter(self, watched, event):
        # Reposition numpadFrame whenever buttonsFrame is resized
        if watched == self.ui.buttonsFrame and event.type() == QEvent.Type.Resize:
            self.update_numpad_position()
        return super().eventFilter(watched, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_numpad_position()

    def update_numpad_position(self):
        """
        Positions numpadFrame at the top-right corner of buttonsFrame and keeps it on top.
        When the window shrinks, numpadFrame covers mainButtonsFrame.
        """

        if AppGlobals.show_left_side_keyboard and AppGlobals.show_numpad:
            if self.ui.buttonsFrame.isHidden():
                self.ui.buttonsFrame.show()
            x_pos = self.ui.leftSideFrame.width()
            self.ui.numpadFrame.move(x_pos, 0)
            if self.ui.leftSideFrame.isHidden():
                self.ui.leftSideFrame.show()
            if self.ui.numpadFrame.isHidden():
                self.ui.numpadFrame.show()
        elif AppGlobals.show_numpad:
            if self.ui.buttonsFrame.isHidden():
                self.ui.buttonsFrame.show()
            if self.ui.numpadFrame.isHidden():
                self.ui.numpadFrame.show()
            # Calculate x position to keep numpad anchored to the right edge
            x_pos = max(0, self.ui.buttonsFrame.width() - self.ui.numpadFrame.width())
            self.ui.numpadFrame.move(x_pos, 0)

            if self.ui.leftSideFrame.geometry().intersects(self.ui.numpadFrame.geometry()):
                self.ui.leftSideFrame.hide()
                # Place numpadFrame in center of buttonsFrame if it overlaps mainButtonsFrame
                center_x = max(0, (self.ui.buttonsFrame.width() - self.ui.numpadFrame.width()) // 2)
                self.ui.numpadFrame.move(center_x, 0)
            else:
                self.ui.leftSideFrame.show()                
        elif AppGlobals.show_left_side_keyboard:
            if self.ui.buttonsFrame.isHidden():
                self.ui.buttonsFrame.show()
            # Show left side keyboard
            if self.ui.leftSideFrame.isHidden():
                self.ui.leftSideFrame.show()
            x_pos = max(0, self.ui.buttonsFrame.width() - self.ui.leftSideFrame.width())
            self.ui.numpadFrame.move(x_pos, 0)

            if (self.ui.leftSideFrame.width() + self.ui.numpadFrame.width()) > self.ui.buttonsFrame.width():
                self.ui.numpadFrame.hide()
                # Place in center
                center_x = max(0, (self.ui.buttonsFrame.width() - self.ui.leftSideFrame.width()) // 2)
                self.ui.leftSideFrame.move(center_x, 0)
            else:
                self.ui.leftSideFrame.move(0, 0)
                x_pos = self.ui.buttonsFrame.width() - self.ui.numpadFrame.width()
                self.ui.numpadFrame.move(x_pos, 0)
                self.ui.numpadFrame.show()                
        else:
            # Hide keyboard
            if self.ui.buttonsFrame.isVisible():
                self.ui.buttonsFrame.hide()

# main
def main():
    # --- IMPORTANT FOR WINDOWS TASKBAR ICON ---
    # Set a unique Application User Model ID (AppUserModelID)
    # This helps Windows identify your application and display its icon correctly in the taskbar.
    # Choose a unique string for your application, e.g., "YourCompany.YourProduct.SubProduct.Version"
    myappid = 'Kudaschov.ViCalc.Application.5.0' # Example unique ID
    try:
        if sys.platform == 'win32': # Only apply on Windows
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
            print("AppUserModelID set successfully.")
    except AttributeError:
        print("Could not set AppUserModelID (likely not Windows or older OS).")

    QCoreApplication.setOrganizationName("Kudaschov")
    QCoreApplication.setApplicationName("ViCalc")

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()