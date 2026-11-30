"""Shared helpers for the catalog notebooks (dso_catalog, spectroscopy_catalog, vs_catalog).

Notebooks import this from the repo root (Jupyter's working directory). After editing this
file, restart the notebook kernel so the change is picked up.
"""

import time
import urllib.request

import pandas as pd
from astropy.coordinates import SkyCoord, get_constellation
import astropy.units as u


# ── SIMBAD ──

# SIMBAD mirrors, tried in order; the first that connects is used for the whole run.
# CDS Strasbourg (the primary) has been degraded since a 2026-11 cybersecurity incident
# (status: https://simbad.u-strasbg.fr/). CfA's mirror holds data up to 2026-10-14.
# Mirrors (IDIA especially) intermittently drop connections, hence the retries.
SIMBAD_SERVERS = ["simbad.harvard.edu", "simbad.idia.ac.za", "simbad.cds.unistra.fr"]


def connect_simbad(*fields, probe_timeout=20, attempts=3):
    """Return a Simbad client on the first reachable mirror. A quick HTTP probe of each
    mirror's TAP endpoint skips a hung server in seconds instead of astroquery's minute-plus."""
    from astroquery.simbad import Simbad, conf as simbad_conf
    for server in SIMBAD_SERVERS:
        try:
            with urllib.request.urlopen(f"https://{server}/simbad/sim-tap/capabilities",
                                        timeout=probe_timeout):
                pass
        except Exception as e:
            print(f"SIMBAD: {server} unavailable ({type(e).__name__}: {str(e)[:100]})")
            continue
        if server not in simbad_conf.servers_list:   # astroquery only knows CDS + Harvard
            simbad_conf.servers_list.append(server)
        for attempt in range(1, attempts + 1):
            try:
                s = Simbad()
                s.server = server
                s.add_votable_fields(*fields)
                print(f"SIMBAD: using {server}")
                return s
            except Exception as e:
                print(f"SIMBAD: {server} setup attempt {attempt} failed ({type(e).__name__})")
                time.sleep(2)
    raise RuntimeError(f"No SIMBAD server reachable: {SIMBAD_SERVERS}")


def simbad_query(simbad, name, attempts=3):
    """query_object with retries for dropped connections; re-raises the last error."""
    for attempt in range(1, attempts + 1):
        try:
            return simbad.query_object(name)
        except Exception:
            if attempt == attempts:
                raise
            time.sleep(2)


# ── Constellations ──

# astropy's get_constellation misspells a few IAU names; correct them to the standard spelling.
ASTROPY_CONSTELLATION_FIXES = {
    "Ophiucus":         "Ophiuchus",
    "Chamaleon":        "Chamaeleon",
    "Crux ":            "Crux",
    "Pisces Austrinus": "Piscis Austrinus",
}


def constellation_at(ra_hours, dec_deg):
    """IAU constellation (full name, standard spelling) containing the position, or None if
    either coordinate is missing. RA in decimal hours, Dec in decimal degrees."""
    if ra_hours is None or dec_deg is None or pd.isna(ra_hours) or pd.isna(dec_deg):
        return None
    name = get_constellation(SkyCoord(ra=ra_hours * 15 * u.degree, dec=dec_deg * u.degree))
    return ASTROPY_CONSTELLATION_FIXES.get(name, name)


# ── Validation ──

def common_validation_errors(df):
    """Checks every catalog shares: each row has ra/dec, and objectIds are unique.
    Returns a list of error strings (empty when both pass)."""
    errors = []
    missing_coords = df[df["ra"].isna() | df["dec"].isna()]["objectId"].tolist()
    if missing_coords:
        errors.append(f"Missing ra/dec for: {missing_coords}")
    dupes = df[df.duplicated("objectId")]["objectId"].tolist()
    if dupes:
        errors.append(f"Duplicate objectIds: {dupes}")
    return errors
