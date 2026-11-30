"""A hidden Easter Egg at the very bottom of Archive Search.

Two real NASA images that look like faces, and what actually caused them.
The section is a collapsed expander, so it never interrupts searching:
opening or closing it happens in the browser and does not rerun the page.

The photos, titles, and NASA links come from our own database records. The
short stories, capture years, and credits are static text checked against
NASA's Photojournal pages (the database stores no credit for these records,
and the 1976 photo's metadata date is the day NASA added it to the archive).
"""

from html import escape

import streamlit as st

import data_access
from views.components import has_text, thumbnail_html

HEADING = "✨ Psst... We Found Something Strange in Space!"
TEASER = "Scroll-to-the-bottom bonus: click to reveal two surprising stories hidden in NASA's images."

FACE_ON_MARS = {
    "key": "face_on_mars",
    "title": "A Face on Mars? 👽",
    "hook": ("In 1976, NASA's Viking 1 orbiter photographed a Martian hill that looked like a human "
             "face, and some people wondered if aliens had built it."),
    "explanation": ("Sharper photos from Mars Global Surveyor, like this 2001 view, show a natural "
                    "landform. Low sunlight, shadows, and missing data dots made the “eyes” "
                    "and “mouth.”"),
    # (NASA ID, caption, credit). The first photo is optional; the second is the featured record.
    "photos": [
        ("PIA01141", "1976 · Viking 1", "NASA/JPL"),
        ("PIA03225", "2001 · Mars Global Surveyor", "NASA/JPL/MSSS"),
    ],
    "required": "PIA03225",
    "source_label": "NASA Photojournal: the Face on Mars",
    "source_url": "https://science.nasa.gov/photojournal/highest-resolution-view-of-face-on-mars/",
}

SMILING_CLUSTER = {
    "key": "smiling_cluster",
    "title": "The Universe Is Smiling! 😊",
    "hook": "In 2015, NASA released a Hubble image of a galaxy cluster that looks just like a smiley face.",
    "explanation": ("The two “eyes” are bright galaxies in cluster SDSS J1038+4849. The smile "
                    "is light from galaxies far behind it, bent into an arc by the cluster's gravity "
                    "(gravitational lensing)."),
    "photos": [
        ("PIA18794", "2015 · Hubble Space Telescope", "NASA/ESA/JPL-Caltech"),
    ],
    "required": "PIA18794",
    "source_label": "NASA Photojournal: Smile, and the Universe Smiles With You",
    "source_url": "https://science.nasa.gov/photojournal/smile-and-the-universe-smiles-with-you/",
}

STORIES = (FACE_ON_MARS, SMILING_CLUSTER)
NASA_IDS = tuple(nasa_id for story in STORIES for nasa_id, _, _ in story["photos"])


def missing_record_note(nasa_id):
    return (f"NASA record {nasa_id} is not available in our database right now, "
            "so its photo is not shown.")


def link_html(url, label):
    return (f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">'
            f"{escape(label)}</a>")


def story_card_html(story, records):
    """One story card built only from photos whose records exist in the database.

    Returns the HTML and the list of NASA IDs that could not be shown.
    """
    shown, missing = [], []
    for nasa_id, caption, credit in story["photos"]:
        record = records.get(nasa_id)
        if record is None or not has_text(record.get("image_url")):
            missing.append(nasa_id)
        else:
            shown.append((nasa_id, caption, credit, record))

    if story["required"] in missing:
        # Never swap in a different picture: say what is missing instead.
        return f'<div class="egg-missing">{escape(missing_record_note(story["required"]))}</div>', missing

    figures = "".join(
        "<figure>"
        + thumbnail_html(record["image_url"], f"{record['title']} ({nasa_id})", css_class="thumb egg")
        + f"<figcaption>{escape(caption)}</figcaption></figure>"
        for nasa_id, caption, _, record in shown
    )
    ids = " · ".join(
        link_html(record["page_url"], nasa_id) if has_text(record.get("page_url")) else escape(nasa_id)
        for nasa_id, _, _, record in shown
    )
    credits = "; ".join(dict.fromkeys(credit for _, _, credit, _ in shown))
    label = "NASA IDs" if len(shown) > 1 else "NASA ID"
    html = (
        f'<div class="egg-photos n{len(shown)}">{figures}</div>'
        f'<div class="egg-title">{escape(story["title"])}</div>'
        f'<p class="egg-hook">{escape(story["hook"])}</p>'
        f'<p class="egg-why"><b>What it really is:</b> {escape(story["explanation"])}</p>'
        f'<div class="egg-meta">{label}: {ids} · Credit: {escape(credits)}</div>'
        f'<div class="egg-source">{link_html(story["source_url"], story["source_label"] + " ↗")}</div>'
    )
    return html, missing


def render_easter_egg():
    """Collapsed section with two NASA 'face' stories; independent of every Archive Search filter."""
    with st.container(key="easter_egg"):
        st.markdown(f'<div class="egg-teaser">{escape(TEASER)}</div>', unsafe_allow_html=True)
        # on_change="ignore": opening or closing it does not rerun the page.
        with st.expander(HEADING, expanded=False, key="easter_egg_expander", on_change="ignore"):
            st.markdown('<div class="egg-intro">Two NASA images that fooled human eyes. Our brains '
                        'love finding faces, even in rocks and galaxies.</div>', unsafe_allow_html=True)
            records = {row["source_id"]: row
                       for row in data_access.get_images_by_id(NASA_IDS).to_dict("records")}
            columns = st.columns(len(STORIES), gap="medium")
            for column, story in zip(columns, STORIES):
                with column.container(border=True, height="stretch", key=f"egg_card_{story['key']}"):
                    html, _ = story_card_html(story, records)
                    st.markdown(html, unsafe_allow_html=True)
