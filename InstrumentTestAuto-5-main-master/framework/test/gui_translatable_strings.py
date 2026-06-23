from __future__ import absolute_import

from collections import OrderedDict

PATIENT_TEST_WORKFLOW_STRING_IDS = ["PTDET_MO_HDR_CONFMPATIDTTL", "INSTLOTC_MO_HDR_NOTFOUND",
                                    "INSSTRP_MO_HDR_SELSAMPTYP",
                                    "SHARED_MO_HDR_CONFMTST"]
SAMPLE_APPLICATION_MODAL_IDS = ["TSTAPPSM_MO_MSG_SMPLAPPLCTNWRNG", "TSTAPPSM_MO_HDR_SMPLAPPLCTNWRNG"]


class GuiTranslatableStrings:
    """
    Class to import strings provided by the translation team for all text tags in the SW. This is an example with static
    _strings; however _strings can be imported in the __init__() if coming from an external file.
    """
    _strings = OrderedDict([('PTDET_MO_HDR_CONFMPATIDTTL',
                             {'English': 'Confirm Patient Details',
                              'French': 'Confirmer renseignements patient',
                              'German': 'Patienteninfo. bestätigen',
                              'Italian': 'Conferma dati paziente',
                              'Spanish': 'Confirmar información paciente',
                              'Swedish': 'Bekräfta patientinformation',
                              'Danish': 'Bekræft patientoplysninger',
                              'Finnish': 'Vahvista potilastiedot',
                              'Norwegian': 'Bekreft pasientopplysninger',
                              'Dutch': 'Patiëntgegevens bevestigen',
                              'Portuguese Portugal': 'Confirmar dados do doente',
                              'Japanese': '患者情報を確認してください',
                              'Portuguese Brasil': 'Confirmar detalhes do paciente'}
                             ),
                            ('INSTLOTC_MO_HDR_NOTFOUND',
                             {'English': 'Install Lot Cal File',
                              'French': 'Installer le fichier de calibration du lot',
                              'German': 'Chargen-Kal.Datei inst.',
                              'Italian': 'Installa file di cal. lotto',
                              'Spanish': 'Instalar archivo',
                              'Swedish': 'Installera LOT-kal.fil',
                              'Danish': 'Installer Lot kalibreringsfil',
                              'Finnish': 'Asenna erän kalibr.t.',
                              'Norwegian': 'Installer lotkal.fil',
                              'Dutch': 'Lotkalibratiebestand installeren',
                              'Portuguese Portugal': 'Instalar ficheiro de cal. lote',
                              'Japanese': 'ロット較正ファイルインストール',
                              'Portuguese Brasil': 'Instalar arq. lote cal.'}),
                            ('INSSTRP_MO_HDR_SELSAMPTYP',
                             {'English': 'Select Sample Type',
                              'French': 'Sélectionner le type d’échantillon',
                              'German': 'Probentyp auswählen',
                              'Italian': 'Selezionare tipo di campione',
                              'Spanish': 'Seleccionar tipo de muestra',
                              'Swedish': 'Välj provtyp', 'Danish': 'Vælg prøvetype',
                              'Finnish': 'Valitse näytetyyppi',
                              'Norwegian': 'Velg prøvetype',
                              'Dutch': 'Monstertype selecteren',
                              'Portuguese Portugal': 'Selecionar tipo de amostra',
                              'Japanese': '検体種を選択してください',
                              'Portuguese Brasil': 'Selecionar tipo de amostra'}),
                            ('SHARED_MO_HDR_CONFMTST',
                             {'English': 'Confirm Test and Sample Type',
                              'French': 'Confirmer test et type d’échant.',
                              'German': 'Test und Probentyp bestätigen',
                              'Italian': 'Conferma test e tipo di campione',
                              'Spanish': 'Confirmar test y tipo de muestra',
                              'Swedish': 'Bekräfta analys och provtyp',
                              'Danish': 'Bekræft analyse og prøvetype',
                              'Finnish': 'Vahvista testi- ja näytetyyppi',
                              'Norwegian': 'Bekreft analyse- og prøvetype',
                              'Dutch': 'Test- en monstertype bevestigen',
                              'Portuguese Portugal': 'Confirmar tipo de teste/amostra',
                              'Japanese': '測定ﾀｲﾌﾟ/検体種を確定してください',
                              'Portuguese Brasil': 'Confirmar tipo de teste e amostra'}),
                            ('TSTAPPSM_MO_MSG_SMPLAPPLCTNWRNG',
                             {'English': 'Only apply one drop. Sample detection may take up to 15 seconds.',
                              'French': "Ne déposer qu'une seule goutte. La détection de l'échantillon peut prendre jusqu'à 15 secondes.",
                              'German': 'Nur einen Tropfen auftragen. Probenerkennung kann bis zu 15 Sekunden dauern.',
                              'Italian': 'Applicare una sola goccia. Il rilevamento del campione può impiegare fino a 15 secondi.',
                              'Spanish': 'Aplique solamente una gota. La detección de la muestra puede tardar 15 segundos',
                              'Swedish': 'Tillsätt endast en droppe, det kan ta upp till 15 sekunder för att detektera prov.',
                              'Danish': 'Påfør kun en dråbe. Prøve detektion kan tage op til 15 sek',
                              'Finnish': 'Lisää vain yksi pisara näytettä. Näytteen tunnistus voi kestää 15 sekuntia.',
                              'Norwegian': 'Påfør kun én dråpe. Detektering av prøve kan ta opptil 15 sekunder.',
                              'Dutch': 'Slechts één druppel aanbrengen. Monster detectie kan tot 15 seconden duren.',
                              'Portuguese Portugal': 'Utilize apenas uma gota. Detecção de amostras podem levar até 15 segundos.',
                              'Japanese': '一滴だけを添加してください。\nサンプル検出には\n15秒までかかることがあります。',
                              'Portuguese Brasil': 'Utilize apenas uma gota. Detecção de amostras pode levar até 15 segundos.'}),
                            ('TSTAPPSM_MO_HDR_SMPLAPPLCTNWRNG',
                             {'English': 'Sample Application',
                              'French': "Application de l'échantillon",
                              'German': 'Probenauftrag',
                              'Italian': 'Applicazione del campione',
                              'Spanish': 'Aplicación de la muestra',
                              'Swedish': 'Applicering av prov',
                              'Danish': 'Prøve påføring',
                              'Finnish': 'Näytteen lisääminen',
                              'Norwegian': 'Påføring av prøve',
                              'Dutch': 'Monster aanbrengen',
                              'Portuguese Portugal': 'Aplicação da amostra',
                              'Japanese': 'サンプル滴下',
                              'Portuguese Brasil': 'Aplicação da amostra'}),
                            ])

    @property
    def text_dictionary(self):
        return self._strings

    @property
    def all_tags(self):
        return self._strings.keys()

    def translated_string(self, tag, language):
        """
        Return translated text for provided text tag in provided language. Available text tags can be gotten from
        'all_tags' above. Language must exist in SUPPORTED_LANGUAGES above.
        :param tag: str: text tag to get text for, e.g. "ABOUT_MA_LBL_INSTRNAME"
        :param language: str: Language to get text for, e.g. "French"
        :return str: text in English
        """
        return self._strings[tag][language]

    def english_string(self, tag):
        """
        Return English text for a specific text tag. Available text tags can be gotten from 'all_tags' above.
        :param tag: str: text tag to get text for, e.g. "ABOUT_MA_LBL_INSTRNAME"
        :return str: text in English
        """
        return self._strings[tag]["English"]

    def all_strings(self, tag):
        """
        Return all strings for a specific text tag. Available text tags can be gotten from 'all_tags' above.
        :param tag: str: text tag to get text for. e.g. "ABOUT_MA_LBL_INSTRNAME"
        :return: dict: language: text, e.g.
        {
            "Swedish": "Instrumentets namn:",
            "Danish": "Instrumentnavn:",
            "Dutch": "Naam Instrument:",
            "Finnish": "Laitteen nimi:",
            "German": "Bez. Instrument:",
            "English": "Instrument Name:",
            "Japanese": "\u6a5f\u5668\u540d\uff1a",
            "French": "Nom (Instrument) :",
            "Portuguese Brasil": "Nome do Instrument:",
            "Portuguese Portugal": "Nome do Instrument:",
            "Norwegian": "Navn p\xe5 instrument:",
            "Spanish": "Nombre Instrument:",
            "Italian": "Nome Instrument:",
        }
        """
        return self._strings[tag]
