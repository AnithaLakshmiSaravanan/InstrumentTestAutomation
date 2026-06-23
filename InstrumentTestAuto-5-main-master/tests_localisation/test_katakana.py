from PIL import Image

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import PATIENT_DETAIL_SCREEN
from framework.page_objects.ui_object import UIObject
from framework.test.screenshot_delimiters import START_SCREENSHOT, END_SCREENSHOT

LANGUAGE_JAPANESE = "Language 9"
LASTNAME_FIRST_CHARS = UIObject(185, 262, 61, 43)
# Set below to true to regenerate golden images instead of comparing against them
# Run ci_scripts/log_to_png.py <log> to generate images from log once run completes
# Golden images must be checked manually for correctness after generation
GENERATE_GOLDEN_IMAGES = False

KATAKANA_MAP = {
    # Mapping of lower-case romaji syllables to their corresponding Katakana characters.
    'a': 'ア', 'i': 'イ', 'u': 'ウ', 'e': 'エ', 'o': 'オ',
    'xa': 'ァ', 'xi': 'ィ', 'xu': 'ゥ', 'xe': 'ェ', 'xo': 'ォ', 'xya': 'ャ', 'xyu': 'ュ', 'xyo': 'ョ',
    'la': 'ァ', 'li': 'ィ', 'lu': 'ゥ', 'le': 'ェ', 'lo': 'ォ', 'lya': 'ャ', 'lyu': 'ュ', 'lyo': 'ョ',
    'ka': 'カ', 'ki': 'キ', 'ku': 'ク', 'ke': 'ケ', 'ko': 'コ', 'kya': 'キャ', 'kyu': 'キュ', 'kyo': 'キョ',
    'kyi': 'キィ', 'kye': 'キェ', 'kwa': 'クァ',
    'ca': 'カ', 'cu': 'ク', 'co': 'コ',
    'ga': 'ガ', 'gi': 'ギ', 'gu': 'グ', 'ge': 'ゲ', 'go': 'ゴ', 'gya': 'ギャ', 'gyu': 'ギュ', 'gyo': 'ギョ',
    'gyi': 'ギィ', 'gye': 'ギェ', 'gwa': 'グァ',
    'sa': 'サ', 'si': 'シ', 'su': 'ス', 'se': 'セ', 'so': 'ソ', 'sya': 'シャ', 'syu': 'シュ', 'syo': 'ショ',
    'syi': 'シィ', 'sye': 'シェ',
    'shi': 'シ', 'sha': 'シャ', 'shu': 'シュ', 'sho': 'ショ', 'she': 'シェ',
    'za': 'ザ', 'zi': 'ジ', 'zu': 'ズ', 'ze': 'ゼ', 'zo': 'ゾ', 'zya': 'ジャ', 'zyu': 'ジュ', 'zyo': 'ジョ',
    'zyi': 'ジィ', 'zye': 'ジェ',
    'ji': 'ジ', 'ja': 'ジャ', 'ju': 'ジュ', 'jo': 'ジョ', 'je': 'ジェ', 'jyi': 'ジィ',
    'ta': 'タ', 'ti': 'チ', 'tu': 'ツ', 'te': 'テ', 'to': 'ト', 'tya': 'チャ', 'tyu': 'チュ', 'tyo': 'チョ',
    'tyi': 'チィ', 'tye': 'チェ', 'twu': 'トゥ',
    'chi': 'チ', 'cha': 'チャ', 'chu': 'チュ', 'cho': 'チョ', 'che': 'チェ', 'tsu': 'ツ', 'cyi': 'チィ',
    'da': 'ダ', 'di': 'ヂ', 'du': 'ヅ', 'de': 'デ', 'do': 'ド', 'dya': 'ヂャ', 'dyu': 'ヂュ', 'dyo': 'ヂョ',
    'dyi': 'ヂィ', 'dye': 'ジェ', 'dwu': 'ドゥ',
    'dha': 'デャ', 'dhu': 'デュ', 'dho': 'デョ', 'dhi': 'ディ', 'dhe': 'デェ',
    'tsa': 'ツァ', 'tse': 'ツェ', 'tso': 'ツォ', 'tsi': 'ツィ',
    'tha': 'テャ', 'thu': 'テュ', 'tho': 'テョ', 'thi': 'ティ', 'the': 'テェ',
    'na': 'ナ', 'ni': 'ニ', 'nu': 'ヌ', 'ne': 'ネ', 'no': 'ノ', 'nya': 'ニャ', 'nyu': 'ニュ', 'nyo': 'ニョ',
    'nyi': 'ニィ', 'nye': 'ニェ',
    'ha': 'ハ', 'hi': 'ヒ', 'hu': 'フ', 'he': 'ヘ', 'ho': 'ホ', 'hya': 'ヒャ', 'hyu': 'ヒュ', 'hyo': 'ヒョ',
    'hyi': 'ヒィ', 'hye': 'ヒェ',
    'ba': 'バ', 'bi': 'ビ', 'bu': 'ブ', 'be': 'ベ', 'bo': 'ボ', 'bya': 'ビャ', 'byu': 'ビュ', 'byo': 'ビョ',
    'byi': 'ビィ', 'bye': 'ビェ',
    'pa': 'パ', 'pi': 'ピ', 'pu': 'プ', 'pe': 'ペ', 'po': 'ポ', 'pya': 'ピャ', 'pyu': 'ピュ', 'pyo': 'ピョ',
    'pyi': 'ピィ', 'pye': 'ピェ',
    'fa': 'ファ', 'fi': 'フィ', 'fu': 'フ', 'fe': 'フェ', 'fo': 'フォ', 'fya': 'フャ', 'fyu': 'フュ', 'fyo': 'フョ',
    'fyi': 'フィ', 'fye': 'フェ',
    'ma': 'マ', 'mi': 'ミ', 'mu': 'ム', 'me': 'メ', 'mo': 'モ', 'mya': 'ミャ', 'myu': 'ミュ', 'myo': 'ミョ',
    'myi': 'ミィ', 'mye': 'ミェ',
    'ya': 'ヤ', 'yu': 'ユ', 'yo': 'ヨ',
    'ra': 'ラ', 'ri': 'リ', 'ru': 'ル', 're': 'レ', 'ro': 'ロ', 'rya': 'リャ', 'ryu': 'リュ', 'ryo': 'リョ',
    'ryi': 'リィ', 'rye': 'リェ',
    'wa': 'ワ', 'wi': 'ウィ', 'we': 'ウェ',
    'va': 'ヴァ', 'vi': 'ヴィ', 'vu': 'ヴ', 've': 'ヴェ', 'vo': 'ヴォ',
    'nn': 'ン',
    'wo': 'ヲ', 'who': 'ウォ',
    'xtsu': 'ッ', 'ltsu': 'ッ',
    'kku': 'ック',
    'ddo': 'ッド',
    'tto': 'ット',
}


class TestKatakana(BaseTestGeneral):

    @staticmethod
    def calculate_similarity(img1, img2):
        """
        Compares two Pillow images and returns a similarity Boolean.
        Abstracted so we can change algorithms if needed.
        """
        return img1.convert('L') == img2.convert('L')

    def test_katakana(self):
        """
        Check that all katakana characters display correctly when entered via the on-screen keyboard.
        Also checks that the clear/X button on the last name field works.
        """
        self.log_start("Test Katakana Display")

        self.settings_add_and_load([LANGUAGE_JAPANESE])

        self.do_login_admin()

        self.touch_ui_object(self.po.home_screen.patient_test_button, wait_for=PATIENT_DETAIL_SCREEN)
        self.touch_ui_object(self.po.patient_detail_entry.last_name_field, wait_for="LOG: Attached Keyboard")

        for kata_keys, kata_chars in KATAKANA_MAP.items():
            self.sleep(1)  # Needs a little extra time for keyboard to be ready sometimes
            image_filename = f"katakana/katakana_{kata_keys}_{kata_chars}"
            # Add spaces on end so we don't screenshot the cursor
            self.text_entry(type_input=kata_keys + "     ", start_upper=False)
            screenshot = self.rgb_dict_to_image(LASTNAME_FIRST_CHARS.get_pixels(title=image_filename))

            try:
                png_img = Image.open(f"tests_localisation/{image_filename}.png").convert('RGB')
                similarity = self.calculate_similarity(png_img, screenshot)
                self.logging.info(f"Katakana character {kata_keys} {kata_chars} similarity: {similarity}")
                assert GENERATE_GOLDEN_IMAGES or similarity, \
                    f"Katakana character {kata_keys} {kata_chars} similarity fail: {similarity}"
            except FileNotFoundError:
                self.logging.info(f"Reference image not found for {kata_keys} {kata_chars}, "
                                  f"skipping similarity check.")
                # If we are generating golden images on this run, don't stop on missing reference images
                assert GENERATE_GOLDEN_IMAGES, f"Reference image not found for {kata_keys} {kata_chars}"

            self.touch_ui_object(self.po.patient_detail_entry.last_name_clear_x)
            # Log and also take a few ms before trying to enter new text
            self.logging.info("Cleared last name field")

        self.log_complete()
