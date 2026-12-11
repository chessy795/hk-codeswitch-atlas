"""Reviewed inventory and local-frame rules adapted from the Wave 6 pilot."""
import re
from html.parser import HTMLParser

# Only these authored lexical forms can become data-dependent output strings.
VERBS = set("""add apply approve ask backup ban block book bookkeep boost browse buy call
cancel capture change charge chat check choose claim clear click close collect comment compare
complain complete confirm connect contact control copy count cover cut debug decide delete design
disconnect discuss download drag drop edit email enjoy explain export face fail fill filter finish
fix follow forward get give go google handle help hold ignore import install interview invite join
keep kick leave like link load lock log login logout look loop mark match meet mention merge miss
move mute note open order organize pack park pass paste pause pay pick plan play post practise
prepare press preview print process promote push quit rate read receive recommend reconfirm record
recover refer refresh refund register reject relax reload remind remove renew rent reopen reply
report request reserve reset restart restore retry return review save scan schedule screen search
select sell send set share shift ship shop show skip sort split start stay stop stream study submit
subscribe suggest support tag take tap test text train transfer translate try turn type unblock
undo unfollow uninstall unlock unsubscribe update upgrade upload use verify vote wait watch win work""".split())
ADJS = set("""active awkward bad basic boring busy casual cheap chill classic clean clear close
comfortable common confident cool crazy cute dark decent deep different easy effective efficient
excited expensive extreme fair familiar famous fancy fast fine fit flexible free fresh friendly
fun funny good happy hard hardcore healthy heavy helpful high hot important interesting lame last
late light live local logical long loud low lucky mature messy modern natural negative new nice
normal obvious old open original perfect personal popular positive powerful practical premium
private professional quick quiet random ready real reasonable relaxed relevant risky rude sad safe
serious sharp short sick silent similar simple slow smart smooth soft sorry special stable standard
strange stressful strong stupid successful sweet tired toxic trendy useless valuable weird worth""".split())
NOUNS = set("""account ad address admin agency agent album answer app area article asset assignment
audio backup bag balance band bank base batch battery beat bill blog board body bonus book boss box
brand browser budget buffer bug bus button cable cafe camera campaign campus card case cash cast
category centre certificate challenge chance change channel character chart chat checklist chip
choice class client clip club coach code coffee coin collection college colour combo comment
community company concept concert condition conference connection contact content contract control
copy core cost counter course cover cpu credit crew culture customer cycle data database date deal
deadline decision degree delay delivery demand demo department deposit design designer detail device
diet difference discount discussion disk display document domain download draft drama dream driver
effect email engine equipment error event evidence exam example exercise experience expert extension
fact factor fan feedback fee feed festival field file film filter final finance firm fit flash flow
focus folder font food force form format forum frame friend function fund future gadget game gap gas
gear gift goal grade graph group guide gym habit hall hardware headphone health heat hint history
holiday home host hotel hour house icon idea image impact income industry info input insurance
interest interface internet interview investment invoice issue item job key keyboard label lab laptop
layout lecture level life limit line link list load loan location lock log logo loss lunch machine mail
manager map market marketing mark mask match material meaning media member memory menu message method
mic microphone mission mode model module moment money monitor month mood mouse movie music name need
network news noise note notebook number offer office option order output owner package page panel paper
park part partner party pass password patch path pattern payment pc period permission phone photo picture
piece place plan platform player point policy pool position post power practice presentation pressure
price priority privacy prize problem process product profile program project promotion proof property
provider quality question queue quiz quote range rank rate rating ratio reason receipt record reference
region relationship release reminder remote rent reply report request requirement research resource
response result review reward risk role room round route router rule salary sale sample scene schedule
scheme school score screen script search season seat section sector security segment selection seminar
sensor sentence series server service session setting setup share sheet shift shop shortcut show signal
site size skill slide slot software solution sound source space speaker speed sponsor spot staff stage
standard star start state station status step sticker stock storage store story strategy stream stress
student studio style subject subscription summary supply support survey switch system table tag target
task tax taxi team template term test text theme theory ticket time timeline tip title token tone tool
topic total tour tower track trade traffic trailer train trainer training transfer trend trial trip
trouble tutorial type unit university update upgrade user value version video view visa vision voice
volume vote voucher wage wall wallet warehouse warning warranty waste watch wave web website week
weight wifi window wire word work workshop world zone""".split())
TAGS = set("anyway btw basically honestly actually ok okay sorry well yeah yep nope".split())
PHRASES = set("check in|check out|follow up|set up|by the way|you know|come on|no way|no problem|of course|on call|game over|part time|full time|credit card|social media|day off".split("|"))
VERBS.update(("check in", "check out", "follow up", "set up"))
TAGS.update(("by the way", "you know", "come on", "no way", "no problem", "of course"))
NOUNS.update(("credit card", "social media", "day off"))
VOCAB = VERBS | ADJS | NOUNS | TAGS | PHRASES

SLOTS = ("verb_aspect", "verb_delimitative", "verb_object", "degree_adjective",
         "classifier_noun", "discourse_tag", "light_verb")
OTHER = "unresolved"
HAN = re.compile(r"[㐀-鿿]")
CANTONESE_CUE = re.compile(r"[嘅咗唔冇佢哋喺嗰啲咁咩嚟噉啱嗮晒嘢攞俾畀]")
ASCII_WORD = re.compile(r"[A-Za-z]")
# Match the whole alphabetic stretch so an unlisted English phrase cannot
# contribute one of its component words as a single-word insertion.
RUN = re.compile(r"[A-Za-z0-9_]+(?:[ '\t’./@#_\-]+[A-Za-z0-9_]+)*")
PRIVATE = re.compile(r"(?:https?://|www\.)[^\s<>]+|[\w.+-]+@[\w.-]+\.[A-Za-z]+|[@#＠＃][\w.-]+|(?<![A-Za-z0-9])[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+(?:/[^\s<>]*)?", re.I)
TAG_BOUNDARY = "，,。.!！?？、…：:"
OBJECT = re.compile(r"(?:呢|嗰|依)(?:個|啲|張|份|部|間|條|本|件)|^(?:佢哋|佢地|佢|我哋|你哋|我|你)")
CLASSIFIER = re.compile(r"(?:個|啲|隻|張|份|間|部|條|件|款|套|本|種|架|班|堆|組)$")
DEGREE = re.compile(r"(?:好|幾|太|超|勁|咁|夠|最|非常|比較|更加|十分|有啲)$")


class ReplyText(HTMLParser):
    """Discard markup, quoted replies, embedded code and link contents."""

    hidden = {"blockquote", "a", "pre", "code", "script", "style"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.blocked = []

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.parts.append("\n")
            self.blocked.append(tag)
        elif tag in {"br", "p", "div", "img", "li"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.blocked and self.blocked[-1] == tag:
            self.blocked.pop()
        if tag in self.hidden or tag in {"p", "div", "li"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.blocked:
            self.parts.append(data)


LIGHT = set("backup check design exercise interview presentation project research review show test training update workshop".split())


def classify(item, left, right):
    if item in VERBS:
        if right.startswith(("咗", "緊", "過", "住", "晒", "曬")):
            return "verb_aspect"
        if right.startswith(("下", "吓")):
            return "verb_delimitative"
        if OBJECT.match(right):
            return "verb_object"
    if item in LIGHT and left.endswith(("做", "搞")):
        return "light_verb"
    if item in ADJS and DEGREE.search(left):
        return "degree_adjective"
    if item in NOUNS and CLASSIFIER.search(left):
        return "classifier_noun"
    if item in TAGS and (not left or left[-1] in TAG_BOUNDARY) and (
        not right or right[0] in TAG_BOUNDARY
    ):
        return "discourse_tag"
    return OTHER


def occurrences(body):
    for line in body.splitlines():
        for match in RUN.finditer(line):
            item = " ".join(match.group().lower().split())
            if item not in VOCAB:
                continue
            left = line[:match.start()].rstrip()
            right = line[match.end():].lstrip()
            slot = classify(item, left, right)
            if slot == "discourse_tag":
                left = left.rstrip(TAG_BOUNDARY + " ")
                right = right.lstrip(TAG_BOUNDARY + " ")
            if HAN.fullmatch(left[-1:]) or HAN.fullmatch(right[:1]):
                yield item, slot


