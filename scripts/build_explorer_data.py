#!/usr/bin/env python3
"""Build compact static JSON datasets for the Capitol Hill Daily Planes & Noise Explorer."""
from __future__ import annotations

import collections
import csv
import datetime as dt
import json
import math
import zoneinfo
from pathlib import Path

import tzdata

zoneinfo.reset_tzpath([str(Path(tzdata.__file__).parent / "zoneinfo")])
UTC = dt.timezone.utc
PACIFIC = zoneinfo.ZoneInfo("America/Vancouver")

PASSAGES_CSV = Path(r"E:\CODEX\flight-tracker\reports\FLIGHT_NOISE_P3_TRACE_20260915\full\passages.csv")
P3_UNIQUE_CSV = Path(r"E:\CODEX\flight-tracker\reports\FLIGHT_NOISE_P3_POLICY_LINKAGE_20260930\reasonably_linked_unique.csv")
ADSBLOL_FALL_PASSAGES_CSV = Path(r"E:\CODEX\flight-tracker\data\adsblol_202609_12\passages_202609_12.csv")
ADSBLOL_FALL_NOISE_CSV = Path(r"E:\CODEX\flight-tracker\reports\FLIGHT_NOISE_ADSBLOL_202609_12\all_overflights_noise.csv")
ADSBLOL_REFRESH_PASSAGES_CSV = Path(r"E:\CODEX\flight-tracker\data\adsblol_202612_refresh\passages_20261216_30.csv")
ADSBLOL_REFRESH_NOISE_CSV = Path(r"E:\CODEX\flight-tracker\reports\FLIGHT_NOISE_ADSBLOL_202612_REFRESH\all_overflights_noise.csv")

OUT_DATA = Path(r"E:\CODEX\capitol-hill-airspace\public\data")
OUT_MONTHS = OUT_DATA / "months"

WIDEBODY_TYPES = {
    "B788", "B789", "B78X", "B77W", "B77L", "B772", "B773", "B762", "B763", "B764", "B744", "B748",
    "A332", "A333", "A338", "A339", "A359", "A35K", "A388", "A343", "A346", "MD11", "DC10",
}
HELI_TYPES = {
    "S76", "A169", "B06", "B407", "B412", "B212", "B429", "EC35", "EC45", "EC55",
    "AS50", "AS55", "AS35", "R44", "R22", "R66", "MD52", "H500", "S92", "AW39", "A139",
    "G2CA", "B505", "B105", "HMBD",
}
TURBOPROP_TYPES = {
    "DH8D", "DH8C", "DH8B", "DH8A", "DH3T", "DH2T", "B190", "B350", "BE20", "BE30", "BE9L", "SF34",
    "PC12", "C208", "DHC6", "SW4", "AT72", "AT75", "AT76", "TBM7", "TBM8", "TBM9", "JS31", "JS32",
}
LIGHT_PISTON_TYPES = {
    "C172", "C177", "C182", "C185", "C152", "C206", "C210", "COL4",
    "PA31", "PA18", "PA28", "P28A", "PA32", "PA34", "PA38", "PA44",
    "DA40", "DA42", "SR20", "SR22", "DHC2", "DHC3", "BE36", "M20P",
    "LNC2", "RV6", "RV7", "RV10", "AA1", "AA5", "B14A",
}
NARROWBODY_AND_BIZ_JETS = {
    "B733", "B734", "B735", "B736", "B737", "B738", "B739", "B38M", "B39M", "B752", "B753",
    "A318", "A319", "A320", "A321", "A20N", "A21N", "BCS1", "BCS3", "A220", "A221", "A223",
    "CRJ1", "CRJ2", "CRJ7", "CRJ9", "CRJX",
    "E135", "E145", "E170", "E175", "E190", "E195", "E295", "E75L", "E75S",
    "RJ70", "RJ85", "RJ1H", "RJ100", "BA46", "B462", "B463",
    "GLF4", "GLF5", "GLF6", "GLEX", "GL5T", "GL7T", "CL30", "CL35", "CL60",
    "C25A", "C25B", "C25C", "C510", "C525", "C550", "C560", "C56X", "C680", "C750",
    "LJ31", "LJ35", "LJ40", "LJ45", "LJ60", "LJ75", "FA50", "F900", "FA7X", "F2TH",
    "E50P", "E545", "E550", "E55P", "HDJT", "H25B", "GALX", "PRM1", "BE40", "EA50",
}


def classify_cat(t: str) -> str:
    t = (t or "").strip().upper()
    if not t or t in ("UNKNOWN", "ZZZZ"):
        return "Unknown"
    if t in WIDEBODY_TYPES:
        return "Widebody Jet"
    if t in HELI_TYPES:
        return "Helicopter"
    if t in TURBOPROP_TYPES:
        return "Turboprop"
    if t in LIGHT_PISTON_TYPES:
        return "Light Aircraft"
    if t in NARROWBODY_AND_BIZ_JETS:
        return "Jet"
    return "Unknown"


def parse_json_first(val: str) -> str:
    if not val:
        return ""
    s = val.strip()
    if s.startswith("["):
        try:
            arr = json.loads(s)
            for item in arr:
                if item and str(item).strip():
                    return str(item).strip()
            return ""
        except Exception:
            pass
    return s


def quantile_val(nums: list[float], p: float) -> float | None:
    if not nums:
        return None
    s = sorted(nums)
    pos = (len(s) - 1) * p
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (pos - lo), 1)


def median_val(nums: list[float]) -> float | None:
    return quantile_val(nums, 0.5)


def main() -> None:
    OUT_DATA.mkdir(parents=True, exist_ok=True)
    OUT_MONTHS.mkdir(parents=True, exist_ok=True)

    # 1. Load passages.csv (Jan 1, 2025 – Aug 31, 2026)
    daily_adsb_tot: collections.Counter[str] = collections.Counter()
    passage_lookup: dict[str, dict] = {}
    with PASSAGES_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t_first = r["first_point_utc"]
            if not t_first:
                continue
            dt_utc = dt.datetime.fromisoformat(t_first.replace("Z", "+00:00"))
            d_local = dt_utc.astimezone(PACIFIC).strftime("%Y-%m-%d")
            daily_adsb_tot[d_local] += 1
            passage_lookup[r["passage_key"]] = {
                "cs": parse_json_first(r.get("callsigns", "")),
                "rng": r.get("slant_range_m", ""),
            "t_cpa_utc": r["t_cpa_utc"],
            }

    # 1b. Add Sep 1 – Dec 30, 2026 adsb.lol passages (deduped by passage_key)
    seen_fall_passages: set[str] = set()
    for p_csv in (ADSBLOL_FALL_PASSAGES_CSV, ADSBLOL_REFRESH_PASSAGES_CSV):
        with p_csv.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                pk_key = r.get("passage_key", "")
                if pk_key in seen_fall_passages:
                    continue
                seen_fall_passages.add(pk_key)
                d_loc = r["ch_date_local"]
                if d_loc:
                    daily_adsb_tot[d_loc] += 1

    # Only windows with both a central reading and a usable reference can support a comparison.
    comparisons: collections.Counter[str] = collections.Counter()
    with P3_UNIQUE_CSV.with_name("passage_policy_linkage.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["central_minus_pooled_leq_db"] and r["raw_peak_utc"]:
                peak = dt.datetime.fromisoformat(r["raw_peak_utc"].replace("Z", "+00:00"))
                comparisons[peak.astimezone(PACIFIC).date().isoformat()] += 1
    assert sum(comparisons.values()) == 1245

    # 2. Load P3_unique_565 (Jun 13 – Aug 31, 2026)
    months_data: dict[str, dict[str, list[dict]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    summer_rows = []
    with P3_UNIQUE_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pk_utc = r["raw_peak_utc"]
            dt_pk_utc = dt.datetime.fromisoformat(pk_utc.replace("Z", "+00:00"))
            dt_pk_loc = dt_pk_utc.astimezone(PACIFIC)
            d_loc = dt_pk_loc.strftime("%Y-%m-%d")
            m_loc = dt_pk_loc.strftime("%Y-%m")
            hr_loc = dt_pk_loc.hour

            p_info = passage_lookup.get(r["passage_key"], {})
            cpa_utc_str = p_info["t_cpa_utc"]
            dt_cpa_loc = dt.datetime.fromisoformat(cpa_utc_str.replace("Z", "+00:00")).astimezone(PACIFIC)

            src_type = (r.get("target_type_code") or "").strip().upper()
            wt_type = parse_json_first(r.get("linked_webtrak_aircraft_types", "")).strip().upper()
            atype = src_type if r["cross_source_identity_state"] == "TYPE_CODE_CORROBORATED" else ""
            wt_label = parse_json_first(r.get("linked_webtrak_flight_labels", ""))
            reg = parse_json_first(r.get("target_registrations", "")) or parse_json_first(r.get("linked_webtrak_tail_numbers", ""))
            cs = wt_label or p_info.get("cs") or reg or r["icao"]

            alt_ft = round(float(r["altitude_ft"])) if r.get("altitude_ft") else None
            rng_m = round(float(p_info["rng"])) if p_info.get("rng") else None
            pk = round(float(r["raw_peak_dba"]), 1)
            rlq = round(float(r["pooled_reference_leq_dba"]), 2) if r.get("pooled_reference_leq_dba") else None
            del_db = round(float(r["central_minus_pooled_leq_db"]), 2) if r.get("central_minus_pooled_leq_db") else None
            clq = round(rlq + del_db, 2) if (rlq is not None and del_db is not None) else None
            wt_key = parse_json_first(r.get("linked_webtrak_track_keys", ""))

            row_obj = {
                "t": dt_pk_loc.strftime("%H:%M:%S"),
                "t_pk": dt_pk_loc.isoformat(),
                "utc_pk": pk_utc,
                "t_cpa": dt_cpa_loc.isoformat(),
                "utc_cpa": cpa_utc_str,
                "cs": cs,
                "icao": r["icao"],
                "type": atype,
                "src_type": src_type,
                "wt_type": wt_type,
                "cat": classify_cat(atype),
                "orig": "",
                "dest": "",
                "alt": alt_ft,
                "rng": rng_m,
                "pk": pk,
                "del": del_db,
                "clq": clq,
                "rlq": rlq,
                "res": None,
                "disp": "LINKED",
                "tm": r.get("cross_source_identity_state", ""),
                "src": "adsb.lol+WebTrak",
                "wk": wt_key or r["passage_key"],
                "ngt": (hr_loc >= 23 or hr_loc < 7),
            }
            months_data[m_loc][d_loc].append(row_obj)
            summer_rows.append((d_loc, row_obj))

    assert len(summer_rows) == 565, f"Expected 565 summer rows, got {len(summer_rows)}"
    summer_ge60 = sum(1 for _, x in summer_rows if x["pk"] >= 60.0)
    assert summer_ge60 == 205, f"Expected 205 summer >=60 dBA, got {summer_ge60}"

    # 3. Load Sep 1 – Dec 30, 2026 adsb.lol + WebTrak noise correlation
    DISP_MAP = {
        "REASONABLY_LINKED_UNIQUE": "LINKED",
        "REASONABLY_LINKED_COMPETING": "COMPETING",
        "ELEVATED_BUT_SCREEN_INCOMPLETE": "ELEV_INCOMPLETE",
        "NO_MATERIAL_LOCAL_ELEVATION": "NO_RISE",
        "INSUFFICIENT_REFERENCE_SUPPORT": "NO_SUPPORT",
        "INSUFFICIENT_ACOUSTIC_SUPPORT": "NO_SUPPORT",
    }
    fall_all_count = 0
    fall_clean_rows = []
    fall_cal_rows = []
    seen_fall_noise: set[str] = set()

    for n_csv in (ADSBLOL_FALL_NOISE_CSV, ADSBLOL_REFRESH_NOISE_CSV):
        with n_csv.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                pk_key = r.get("passage_key", "")
                if pk_key in seen_fall_noise:
                    continue
                seen_fall_noise.add(pk_key)
                fall_all_count += 1
                raw_disp = r["disposition"]
                is_cal = (
                    raw_disp == "REASONABLY_LINKED_UNIQUE"
                    and r["peak_local"]
                    and r["peak_local"][11:16] in ("12:00", "18:00")
                    and r["peak_dba"]
                    and float(r["peak_dba"]) >= 75.0
                )
                disp_code = "CAL_SPIKE" if is_cal else DISP_MAP.get(raw_disp, "NO_SUPPORT")

                cpa_epoch = float(r["nmt_t_cpa_epoch"])
                dt_cpa_utc = dt.datetime.fromtimestamp(cpa_epoch, UTC)
                dt_cpa_loc = dt_cpa_utc.astimezone(PACIFIC)
                cpa_loc_str = dt_cpa_loc.strftime("%Y-%m-%d %H:%M:%S")
                cpa_utc_str = dt_cpa_utc.isoformat().replace("+00:00", "Z")

                if r["peak_local"] and r["peak_epoch"]:
                    peak = dt.datetime.fromtimestamp(int(r["peak_epoch"]), UTC)
                    t_pk = peak.astimezone(PACIFIC).isoformat()
                    assert t_pk[:19].replace("T", " ") == r["peak_local"][:19]
                    utc_pk = peak.isoformat().replace("+00:00", "Z")
                else:
                    t_pk = None
                    utc_pk = None

                ts_str = r["peak_local"] if (r["peak_local"] and disp_code in ("LINKED", "COMPETING", "CAL_SPIKE")) else cpa_loc_str
                d_loc = ts_str[:10]
                m_loc = ts_str[:7]
                t_loc = ts_str[11:19]
                hr_loc = int(t_loc[:2])

                src_type = (r["aircraft_type"] or "").strip().upper()
                wt_type = (r["wt_aircraft_type"] or "").strip().upper()
                atype = src_type if r["type_match"] == "MATCH" else ""
                if r["delta_db"]:
                    comparisons[d_loc] += 1
                cs = (r["wt_flight_label"] or r["callsign"] or r["wt_tail_number"] or r["registration"] or r["icao"]).strip()
                orig = (r["wt_origin"] or "").strip()
                dest = (r["wt_destination"] or "").strip()
                alt_raw = r["alt_geom_ft"] or r["alt_baro_ft"]
                alt_ft = round(float(alt_raw)) if alt_raw else None
                rng_raw = r["wt_nmt_range_m"] or r["nmt_slant_range_m"]
                rng_m = round(float(rng_raw)) if rng_raw else None
                pk = round(float(r["peak_dba"]), 1) if r["peak_dba"] else None
                del_db = round(float(r["delta_db"]), 2) if r["delta_db"] else None
                clq = round(float(r["central_laeq"]), 2) if r["central_laeq"] else None
                rlq = round(float(r["ref_laeq"]), 2) if r["ref_laeq"] else None
                res = round(float(r["wt_residual_s"]), 2) if r["wt_residual_s"] else None

                row_obj = {
                    "t": t_loc,
                    "t_pk": t_pk,
                    "utc_pk": utc_pk,
                    "t_cpa": dt_cpa_loc.isoformat(),
                    "utc_cpa": cpa_utc_str,
                    "cs": cs,
                    "icao": r["icao"],
                    "type": atype,
                    "src_type": src_type,
                    "wt_type": wt_type,
                    "cat": classify_cat(atype),
                    "orig": orig,
                    "dest": dest,
                    "alt": alt_ft,
                    "rng": rng_m,
                    "pk": pk,
                    "del": del_db,
                    "clq": clq,
                    "rlq": rlq,
                    "res": res,
                    "disp": disp_code,
                    "tm": r["type_match"],
                    "src": "adsb.lol+WebTrak",
                    "wk": r["wt_track_key"] or r["passage_key"],
                    "ngt": (hr_loc >= 23 or hr_loc < 7),
                }
                months_data[m_loc][d_loc].append(row_obj)
                if disp_code == "LINKED":
                    fall_clean_rows.append((d_loc, row_obj))
                elif disp_code == "CAL_SPIKE":
                    fall_cal_rows.append((d_loc, row_obj))

    assert fall_all_count == 3809 + 416, f"Expected 4225 fall rows, got {fall_all_count}"
    assert len(fall_cal_rows) == 3, f"Expected 3 calibration spikes, got {len(fall_cal_rows)}"
    assert len(fall_clean_rows) == 1631 + 200, f"Expected 1831 clean fall linked rows, got {len(fall_clean_rows)}"
    fall_ge60 = sum(1 for _, x in fall_clean_rows if x["pk"] is not None and x["pk"] >= 60.0)
    combined_linked = len(summer_rows) + len(fall_clean_rows)
    combined_ge60 = summer_ge60 + fall_ge60
    assert combined_linked == 2396 and combined_ge60 == 800
    assert sum(daily_adsb_tot.values()) == 24156 + 9935 + 1346

    # 4. Build daily_summary.json across 2025-01-01 to 2026-12-30
    start_date = dt.date(2025, 1, 1)
    end_date = dt.date(2026, 12, 30)
    daily_summary = []
    cur = start_date
    while cur <= end_date:
        d_str = cur.isoformat()
        m_str = d_str[:7]
        rows_for_day = months_data.get(m_str, {}).get(d_str, [])
        rows_for_day.sort(key=lambda x: x["t"])

        tot = daily_adsb_tot.get(d_str)
        scr = comparisons[d_str]
        cov = "unavailable" if not scr else "observed"
        if scr and cur in (dt.date(2026, 6, 13), dt.date(2026, 8, 31), dt.date(2026, 9, 7), end_date):
            cov = "partial"
        if cur < dt.date(2026, 6, 13):
            era = "adsb_only_pre_webtrak"
            det = False
        elif cur <= dt.date(2026, 8, 31):
            era = "summer_noise_sampled"
            det = True
        else:
            era = "fall_noise_correlated"
            det = True

        clean_linked = [x for x in rows_for_day if x["disp"] == "LINKED"]
        assert len(clean_linked) <= scr, d_str
        peaks = [x["pk"] for x in clean_linked if x["pk"] is not None]
        cal_cnt = sum(1 for x in rows_for_day if x["disp"] == "CAL_SPIKE")
        g60 = sum(1 for p in peaks if p >= 60.0) if cov != "unavailable" else None
        g65 = sum(1 for p in peaks if p >= 65.0) if cov != "unavailable" else None
        ngt = sum(1 for x in clean_linked if x["ngt"]) if cov != "unavailable" else None
        lnk = len(clean_linked) if cov != "unavailable" else None

        daily_summary.append({
            "d": d_str,
            "era": era,
            "cov": cov,
            "tot": tot,
            "scr": scr,
            "lnk": lnk,
            "g60": g60,
            "g65": g65,
            "ngt": ngt,
            "max": round(max(peaks), 1) if peaks else None,
            "med": median_val(peaks),
            "cal": cal_cnt,
            "det": det,
        })
        cur += dt.timedelta(days=1)

    (OUT_DATA / "daily_summary.json").write_text(
        json.dumps(daily_summary, separators=(",", ":")), encoding="utf-8"
    )

    for m_str, day_dict in sorted(months_data.items()):
        out_m = OUT_MONTHS / f"{m_str}.json"
        out_m.write_text(json.dumps(day_dict, separators=(",", ":")), encoding="utf-8")
        sz_kb = out_m.stat().st_size / 1024
        print(f"Wrote {out_m.name}: {len(day_dict)} days, {sum(len(v) for v in day_dict.values())} rows ({sz_kb:.1f} KB)")
        assert sz_kb < 2048, f"{out_m.name} exceeded 2 MB!"

    # 6. Build meta.json with 3-bucket fleet split (Jet, Known Non-Jet, Unknown) + calibration sensitivity
    all_clean = [x for _, x in summer_rows] + [x for _, x in fall_clean_rows]
    all_incl_cal = all_clean + [x for _, x in fall_cal_rows]

    type_buckets: dict[str, list[float]] = collections.defaultdict(list)
    for x in all_clean:
        if x["pk"] is not None and x["type"]:
            t_key = x["type"]
            type_buckets[t_key].append(x["pk"])

    top_types = []
    for t_key, pks in sorted(type_buckets.items(), key=lambda kv: len(kv[1]), reverse=True)[:15]:
        ge60_t = sum(1 for p in pks if p >= 60.0)
        top_types.append({
            "type": t_key,
            "cat": classify_cat(t_key),
            "n": len(pks),
            "ge60": ge60_t,
            "pct60": round(ge60_t * 100.0 / len(pks), 1),
            "med": median_val(pks),
            "max": round(max(pks), 1),
        })

    all_peaks = [x["pk"] for x in all_clean if x["pk"] is not None]
    incl_peaks = [x["pk"] for x in all_incl_cal if x["pk"] is not None]

    combined_gt60 = sum(1 for p in all_peaks if p > 60.0)
    combined_ge65 = sum(1 for p in all_peaks if p >= 65.0)
    combined_night = sum(1 for x in all_clean if x["ngt"])

    jets = [x for x in all_clean if x["cat"] in ("Widebody Jet", "Jet")]
    non_jets = [x for x in all_clean if x["cat"] in ("Turboprop", "Helicopter", "Light Aircraft")]
    unknowns = [x for x in all_clean if x["cat"] == "Unknown"]
    assert len(jets) + len(non_jets) + len(unknowns) == len(all_clean)

    jet_ge60 = sum(1 for x in jets if x["pk"] is not None and x["pk"] >= 60.0)
    non_jet_ge60 = sum(1 for x in non_jets if x["pk"] is not None and x["pk"] >= 60.0)
    unknown_ge60 = sum(1 for x in unknowns if x["pk"] is not None and x["pk"] >= 60.0)

    meta = {
        "generated_utc": dt.datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "date_min": "2025-01-01",
        "date_max": "2026-12-30",
        "noise_date_min": "2026-06-13",
        "noise_date_max": "2026-12-30",
        "summer_comparisons": 1245,
        "fall_comparisons": sum(comparisons.values()) - 1245,
        "summer_linked": len(summer_rows),
        "summer_ge60": summer_ge60,
        "fall_candidates": fall_all_count,
        "fall_linked": len(fall_clean_rows),
        "fall_ge60": fall_ge60,
        "cal_removed": len(fall_cal_rows),
        "combined_linked": combined_linked,
        "combined_ge60": combined_ge60,
        "combined_gt60": combined_gt60,
        "combined_pct60": round(combined_ge60 * 100.0 / combined_linked, 1),
        "combined_ge65": combined_ge65,
        "combined_night": combined_night,
        "combined_q25_dba": quantile_val(all_peaks, 0.25),
        "combined_median_dba": median_val(all_peaks),
        "combined_q75_dba": quantile_val(all_peaks, 0.75),
        "combined_max_dba": round(max(all_peaks), 1),
        "incl_cal_count": len(all_incl_cal),
        "incl_cal_ge60": sum(1 for p in incl_peaks if p >= 60.0),
        "incl_cal_ge65": sum(1 for p in incl_peaks if p >= 65.0),
        "incl_cal_q25_dba": quantile_val(incl_peaks, 0.25),
        "incl_cal_median_dba": median_val(incl_peaks),
        "incl_cal_q75_dba": quantile_val(incl_peaks, 0.75),
        "incl_cal_max_dba": round(max(incl_peaks), 1),
        "jet_linked": len(jets),
        "jet_ge60": jet_ge60,
        "non_jet_linked": len(non_jets),
        "non_jet_ge60": non_jet_ge60,
        "unknown_linked": len(unknowns),
        "unknown_ge60": unknown_ge60,
        "top_types": top_types,
    }
    (OUT_DATA / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("META:", json.dumps({k: v for k, v in meta.items() if k != "top_types"}, indent=2))


if __name__ == "__main__":
    main()
