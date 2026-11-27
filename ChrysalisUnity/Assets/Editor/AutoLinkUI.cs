// ============================================================================
// AutoLinkUI.cs
// Place this file inside: Assets/Editor/AutoLinkUI.cs
//
// Usage: Unity Top Menu -> Chrysalis -> Auto-Link & Fix Invisible Text
//
// Solves:
//   1. Missing / broken Inspector references to 'timerText' and 'safeDoseOutputText'
//   2. Invisible text caused by TextMeshPro bounding box clipping
//   3. Forces overflowMode = TextOverflowModes.Overflow so text always renders
//   4. Sets fixed fontSize = 20 (or 18), enableAutoSizing = false, alpha = 1.0
//   5. Automatically marks ChrysalisDashboard and scene as Dirty to persist
// ============================================================================

#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public static class AutoLinkUI
{
    // -------------------------------------------------------------------------
    // Candidate Names for Scene Traversal
    // -------------------------------------------------------------------------

    private static readonly string[] TimerTextCandidates =
    {
        "TimerText",
        "Timer",
        "SimTimer",
        "SimulationTimer",
        "chrysalis-sim-timer",
        "SimulationClock",
        "PerformanceClock",
        "ClockText",
        "Clock",
        "TimeDisplay",
        "SimulationTimeText",
        "TimerDisplay",
        "EngineClock",
        "ClockDisplay"
    };

    private static readonly string[] SafeDoseTextCandidates =
    {
        "SafeDoseOutputText",
        "SafeDoseText",
        "SafeDoseValue",
        "SafeDoseVal",
        "SafeDose",
        "top-safe-dose-val",
        "RecommendedSafeDose",
        "RecommendedDoseText",
        "SafeDoseDisplay",
        "DoseOutputText",
        "SafeDoseNumber",
        "SafeDoseAmount",
        "RecommendedSafeDoseText",
        "SafeDoseCardText",
        "OptimalDoseText"
    };

    private static readonly string[] SafeDoseParentCandidates =
    {
        "standalone-safe-dose-box",
        "glass-safe-dose-card",
        "SafeDoseBox",
        "SafeDoseCard",
        "SafeDosePanel",
        "SafeDoseContainer",
        "SafeDoseGroup"
    };

    private static readonly string[] TimerParentCandidates =
    {
        "TimerControlsBox",
        "TimerControlsGroup",
        "TimerGroup",
        "TimerBox",
        "chrysalis-sim-timer-box",
        "TopRightControls",
        "HeaderRight"
    };

    // =========================================================================
    [MenuItem("Chrysalis/Auto-Link & Fix Invisible Text")]
    // =========================================================================
    public static void AutoLinkAndFix()
    {
        string report = "";
        int fixCount = 0;

        // 1. Find ChrysalisDashboard in Active Scene
#if UNITY_2023_1_OR_NEWER
        ChrysalisDashboard dashboard = UnityEngine.Object.FindAnyObjectByType<ChrysalisDashboard>();
#else
        ChrysalisDashboard dashboard = UnityEngine.Object.FindObjectOfType<ChrysalisDashboard>();
#endif

        if (dashboard == null)
        {
            string errMsg = "[AutoLinkUI] ChrysalisDashboard component not found in the active scene!\n" +
                            "Please open the Chrysalis dashboard scene or ensure ChrysalisDashboard is attached to a GameObject.";
            Debug.LogError(errMsg);
            EditorUtility.DisplayDialog("Chrysalis // Auto-Link Error", errMsg, "OK");
            return;
        }

        Undo.RecordObject(dashboard, "Auto-Link UI & Fix Invisible Text");
        report += $"[FOUND] ChrysalisDashboard on GameObject: '{dashboard.gameObject.name}'\n\n";

        // 2. Locate Canvas Root
        Canvas canvas = dashboard.GetComponentInParent<Canvas>();
        if (canvas == null)
        {
#if UNITY_2023_1_OR_NEWER
            canvas = UnityEngine.Object.FindAnyObjectByType<Canvas>();
#else
            canvas = UnityEngine.Object.FindObjectOfType<Canvas>();
#endif
        }

        Transform searchRoot = canvas != null ? canvas.transform : dashboard.transform.root;

        // ---------------------------------------------------------------------
        // 3. Find and Fix Timer Text
        // ---------------------------------------------------------------------
        TextMeshProUGUI timerTMP = dashboard.timerText;

        if (timerTMP == null)
        {
            // Search inside dedicated timer parents first
            foreach (string pName in TimerParentCandidates)
            {
                GameObject parentGO = FindGameObjectByNames(searchRoot, new[] { pName });
                if (parentGO != null)
                {
                    timerTMP = parentGO.GetComponentInChildren<TextMeshProUGUI>(true);
                    if (timerTMP != null) break;
                }
            }

            // Search by candidate names
            if (timerTMP == null)
            {
                GameObject timerGO = FindGameObjectByNames(searchRoot, TimerTextCandidates);
                if (timerGO != null) timerTMP = timerGO.GetComponent<TextMeshProUGUI>();
            }

            // Search by text content matching timer signature
            if (timerTMP == null)
            {
                TextMeshProUGUI[] allTMPs = searchRoot.GetComponentsInChildren<TextMeshProUGUI>(true);
                foreach (TextMeshProUGUI t in allTMPs)
                {
                    if (t.name.ToLowerInvariant().Contains("time") ||
                        t.name.ToLowerInvariant().Contains("clock") ||
                        t.text.Contains("00:00") ||
                        t.text.ToLowerInvariant().Contains("sim time"))
                    {
                        timerTMP = t;
                        break;
                    }
                }
            }

            if (timerTMP != null)
            {
                dashboard.timerText = timerTMP;
                report += $"[AUTO-LINKED] Timer Text: '{timerTMP.gameObject.name}' -> ChrysalisDashboard.timerText\n";
                fixCount++;
            }
            else
            {
                report += "[WARN] Timer Text GameObject could not be located in hierarchy.\n";
            }
        }
        else
        {
            report += $"[OK] Timer Text was already assigned: '{timerTMP.gameObject.name}'\n";
        }

        // Apply visual rendering guarantees to Timer Text
        if (timerTMP != null)
        {
            ApplyVisibleTextGuarantees(timerTMP, "Timer", 20f);
            report += "   -> Forced: enableAutoSizing=false, fontSize=20, overflowMode=Overflow, alpha=1.0\n\n";
            fixCount++;
        }

        // ---------------------------------------------------------------------
        // 4. Find and Fix Safe Dose Text
        // ---------------------------------------------------------------------
        TextMeshProUGUI safeDoseTMP = dashboard.safeDoseOutputText;

        if (safeDoseTMP == null)
        {
            // Search inside dedicated safe dose parents first
            foreach (string pName in SafeDoseParentCandidates)
            {
                GameObject parentGO = FindGameObjectByNames(searchRoot, new[] { pName });
                if (parentGO != null)
                {
                    // Look for value text inside the card
                    TextMeshProUGUI[] tmps = parentGO.GetComponentsInChildren<TextMeshProUGUI>(true);
                    foreach (TextMeshProUGUI t in tmps)
                    {
                        // Exclude small labels like "SAFE DOSE" header
                        if (t.name.ToLowerInvariant().Contains("val") ||
                            t.name.ToLowerInvariant().Contains("num") ||
                            t.name.ToLowerInvariant().Contains("dose") ||
                            t.text.Contains("mg") ||
                            char.IsDigit(t.text.Length > 0 ? t.text[0] : ' '))
                        {
                            safeDoseTMP = t;
                            break;
                        }
                    }
                    if (safeDoseTMP == null && tmps.Length > 0)
                    {
                        safeDoseTMP = tmps[tmps.Length - 1]; // usually last is value
                    }
                    if (safeDoseTMP != null) break;
                }
            }

            // Search by candidate names
            if (safeDoseTMP == null)
            {
                GameObject doseGO = FindGameObjectByNames(searchRoot, SafeDoseTextCandidates);
                if (doseGO != null) safeDoseTMP = doseGO.GetComponent<TextMeshProUGUI>();
            }

            // Search by text content matching safe dose signature
            if (safeDoseTMP == null)
            {
                TextMeshProUGUI[] allTMPs = searchRoot.GetComponentsInChildren<TextMeshProUGUI>(true);
                foreach (TextMeshProUGUI t in allTMPs)
                {
                    if ((t.name.ToLowerInvariant().Contains("dose") || t.text.ToLowerInvariant().Contains("mg")) &&
                        t != timerTMP &&
                        !t.name.ToLowerInvariant().Contains("input"))
                    {
                        safeDoseTMP = t;
                        break;
                    }
                }
            }

            if (safeDoseTMP != null)
            {
                dashboard.safeDoseOutputText = safeDoseTMP;
                report += $"[AUTO-LINKED] Safe Dose Text: '{safeDoseTMP.gameObject.name}' -> ChrysalisDashboard.safeDoseOutputText\n";
                fixCount++;
            }
            else
            {
                report += "[WARN] Safe Dose Text GameObject could not be located in hierarchy.\n";
            }
        }
        else
        {
            report += $"[OK] Safe Dose Text was already assigned: '{safeDoseTMP.gameObject.name}'\n";
        }

        // Apply visual rendering guarantees to Safe Dose Text
        if (safeDoseTMP != null)
        {
            ApplyVisibleTextGuarantees(safeDoseTMP, "SafeDose", 20f);
            report += "   -> Forced: enableAutoSizing=false, fontSize=20, overflowMode=Overflow, alpha=1.0\n\n";
            fixCount++;
        }

        // ---------------------------------------------------------------------
        // 5. Auto-Link Other Telemetry Fields If Unassigned
        // ---------------------------------------------------------------------
        TryAutoLinkAuxiliaryFields(dashboard, searchRoot, ref report, ref fixCount);

        // ---------------------------------------------------------------------
        // 6. Save & Mark Dirty
        // ---------------------------------------------------------------------
        EditorUtility.SetDirty(dashboard);
        if (dashboard.gameObject != null) EditorUtility.SetDirty(dashboard.gameObject);
        UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty();

        string summaryHeader = $"Chrysalis // Auto-Link UI & Fix Invisible Text ({fixCount} fixes applied)\n" +
                              new string('=', 65) + "\n\n";

        Debug.Log(summaryHeader + report);
        EditorUtility.DisplayDialog(
            "Chrysalis // Auto-Link UI & Fix Invisible Text",
            summaryHeader + report + "Save scene (Ctrl+S) to persist links and formatting.",
            "OK"
        );
    }

    /// <summary>
    /// Forces TextMeshProUGUI to ignore bounding box limits and guarantee on-screen visibility.
    /// </summary>
    private static void ApplyVisibleTextGuarantees(TextMeshProUGUI tmp, string label, float fontSize)
    {
        Undo.RecordObject(tmp, $"Fix Invisible {label} Text");

        // 1. Force Overflow mode to defeat bounding-box clipping
        tmp.overflowMode = TextOverflowModes.Overflow;

        // 2. Disable erratic auto-sizing and set solid readable font size
        tmp.enableAutoSizing = false;
        tmp.fontSize = fontSize;

        // 3. Ensure full 100% opacity color
        Color c = tmp.color;
        c.a = 1f;
        tmp.color = c;

        // 4. Ensure GameObject and component are active & enabled
        tmp.gameObject.SetActive(true);
        tmp.enabled = true;

        // 5. Ensure CanvasRenderer does not cull
        CanvasRenderer cr = tmp.GetComponent<CanvasRenderer>();
        if (cr != null)
        {
            cr.cull = false;
        }

        // 6. Expand RectTransform if collapsed to 0
        RectTransform rt = tmp.rectTransform;
        if (rt != null)
        {
            Undo.RecordObject(rt, $"Expand {label} RectTransform");
            Vector2 size = rt.sizeDelta;
            if (size.x < 120f) size.x = 160f;
            if (size.y < 28f) size.y = 36f;
            rt.sizeDelta = size;
            EditorUtility.SetDirty(rt);
        }

        // 7. Ensure layout element does not collapse to 0
        LayoutElement le = tmp.GetComponent<LayoutElement>();
        if (le != null)
        {
            Undo.RecordObject(le, $"Configure {label} LayoutElement");
            if (le.minWidth < 120f) le.minWidth = 140f;
            if (le.minHeight < 28f) le.minHeight = 32f;
            EditorUtility.SetDirty(le);
        }

        EditorUtility.SetDirty(tmp);
        EditorUtility.SetDirty(tmp.gameObject);
    }

    /// <summary>
    /// Auto-links input fields and raw telemetry displays if left unlinked.
    /// </summary>
    private static void TryAutoLinkAuxiliaryFields(ChrysalisDashboard dashboard, Transform root, ref string report, ref int fixCount)
    {
        // Patient ID Input
        if (dashboard.patientIdInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "patient-id", "patientid", "patientidinput", "patient_id" });
            if (inp != null)
            {
                dashboard.patientIdInput = inp;
                report += $"[AUTO-LINKED] patientIdInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Weight Input
        if (dashboard.maternalWeightInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "patient-weight", "patientweight", "weightinput", "maternalweight", "weight" });
            if (inp != null)
            {
                dashboard.maternalWeightInput = inp;
                report += $"[AUTO-LINKED] maternalWeightInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Dose Input
        if (dashboard.doseInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "drug-dose", "drugdose", "doseinput", "dose", "dosemg" });
            if (inp != null)
            {
                dashboard.doseInput = inp;
                report += $"[AUTO-LINKED] doseInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Gestation Weeks Input
        if (dashboard.gestationWeeksInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "gestation-weeks", "gestationweeks", "gestationinput", "gestation", "ga" });
            if (inp != null)
            {
                dashboard.gestationWeeksInput = inp;
                report += $"[AUTO-LINKED] gestationWeeksInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Toxicity Alert Text
        if (dashboard.toxicityAlertText == null)
        {
            TextMeshProUGUI tmp = FindTMPByNames(root, new[] { "toxicityAlertText", "toxicityalert", "warningtext", "alerttext", "toxicitywarning" });
            if (tmp != null)
            {
                dashboard.toxicityAlertText = tmp;
                report += $"[AUTO-LINKED] toxicityAlertText: '{tmp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Preeclampsia Risk Text
        if (dashboard.peRiskText == null)
        {
            TextMeshProUGUI tmp = FindTMPByNames(root, new[] { "peRiskText", "perisk", "preeclampsiarisk", "pe-pct", "pepct" });
            if (tmp != null)
            {
                dashboard.peRiskText = tmp;
                report += $"[AUTO-LINKED] peRiskText: '{tmp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // GDM Risk Text
        if (dashboard.gdmRiskText == null)
        {
            TextMeshProUGUI tmp = FindTMPByNames(root, new[] { "gdmRiskText", "gdmrisk", "gdm-pct", "gdmpct", "diabetesrisk" });
            if (tmp != null)
            {
                dashboard.gdmRiskText = tmp;
                report += $"[AUTO-LINKED] gdmRiskText: '{tmp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Perfusion Index Text
        if (dashboard.perfusionIndexText == null)
        {
            TextMeshProUGUI tmp = FindTMPByNames(root, new[] { "perfusionIndexText", "perfusionindex", "ppi-val", "ppival", "perfusion" });
            if (tmp != null)
            {
                dashboard.perfusionIndexText = tmp;
                report += $"[AUTO-LINKED] perfusionIndexText: '{tmp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Maternal Age Input
        if (dashboard.maternalAgeInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "maternalAgeInput", "ageinput", "sl-age", "maternalage", "age" });
            if (inp != null)
            {
                dashboard.maternalAgeInput = inp;
                report += $"[AUTO-LINKED] maternalAgeInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Systolic BP Input
        if (dashboard.systolicBPInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "systolicBPInput", "sbpinput", "sl-sbp", "systolic", "sbp" });
            if (inp != null)
            {
                dashboard.systolicBPInput = inp;
                report += $"[AUTO-LINKED] systolicBPInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Diastolic BP Input
        if (dashboard.diastolicBPInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "diastolicBPInput", "dbpinput", "sl-dbp", "diastolic", "dbp" });
            if (inp != null)
            {
                dashboard.diastolicBPInput = inp;
                report += $"[AUTO-LINKED] diastolicBPInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Fasting Glucose Input
        if (dashboard.fastingGlucoseInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "fastingGlucoseInput", "glucoseinput", "sl-glucose", "fastingglucose", "glucose" });
            if (inp != null)
            {
                dashboard.fastingGlucoseInput = inp;
                report += $"[AUTO-LINKED] fastingGlucoseInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // sFlt-1/PlGF Input
        if (dashboard.sfltPlgfInput == null)
        {
            TMP_InputField inp = FindInputFieldByNames(root, new[] { "sfltPlgfInput", "sfltinput", "sl-sflt", "sflt", "sflt1" });
            if (inp != null)
            {
                dashboard.sfltPlgfInput = inp;
                report += $"[AUTO-LINKED] sfltPlgfInput: '{inp.gameObject.name}'\n";
                fixCount++;
            }
        }

        // Preset Buttons
        if (dashboard.presetBaselineButton == null)
        {
            GameObject bGo = FindGameObjectByNames(root, new[] { "presetBaselineButton", "PresetBaseline", "baselinebtn", "profile-baseline" });
            if (bGo != null && bGo.GetComponent<Button>() != null) { dashboard.presetBaselineButton = bGo.GetComponent<Button>(); fixCount++; }
        }
        if (dashboard.presetPreeclampsiaButton == null)
        {
            GameObject bGo = FindGameObjectByNames(root, new[] { "presetPreeclampsiaButton", "PresetPreeclampsia", "pebtn", "profile-pe" });
            if (bGo != null && bGo.GetComponent<Button>() != null) { dashboard.presetPreeclampsiaButton = bGo.GetComponent<Button>(); fixCount++; }
        }
        if (dashboard.presetGDMButton == null)
        {
            GameObject bGo = FindGameObjectByNames(root, new[] { "presetGDMButton", "PresetGDM", "gdmbtn", "profile-gdm" });
            if (bGo != null && bGo.GetComponent<Button>() != null) { dashboard.presetGDMButton = bGo.GetComponent<Button>(); fixCount++; }
        }
    }

    private static GameObject FindGameObjectByNames(Transform root, string[] names)
    {
        Transform[] children = root.GetComponentsInChildren<Transform>(true);
        foreach (string name in names)
        {
            string target = name.Trim().ToLowerInvariant();
            foreach (Transform t in children)
            {
                if (t.name.Trim().ToLowerInvariant() == target) return t.gameObject;
            }
        }
        foreach (string name in names)
        {
            string lower = name.Trim().ToLowerInvariant();
            foreach (Transform t in children)
            {
                if (t.name.ToLowerInvariant().Contains(lower)) return t.gameObject;
            }
        }
        return null;
    }

    private static TextMeshProUGUI FindTMPByNames(Transform root, string[] names)
    {
        GameObject go = FindGameObjectByNames(root, names);
        return go != null ? go.GetComponent<TextMeshProUGUI>() : null;
    }

    private static TMP_InputField FindInputFieldByNames(Transform root, string[] names)
    {
        GameObject go = FindGameObjectByNames(root, names);
        return go != null ? go.GetComponent<TMP_InputField>() : null;
    }
}
#endif
