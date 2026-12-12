
def assess_severity(predicted_class, language="en"):

    assessments = {
        "Bird-drop": {
            "severity": "Medium",
            "recommendation": {
                "en": (
                    "Bird droppings are visible on the panel. "
                    "Arrange cleaning by trained maintenance personnel "
                    "following the manufacturer's guidance."
                ),
                "te": (
                    "ప్యానెల్‌పై పక్షుల రెట్టలు కనిపిస్తున్నాయి. "
                    "తయారీదారు సూచనలను అనుసరించి, శిక్షణ పొందిన "
                    "నిర్వహణ సిబ్బందితో శుభ్రం చేయించండి."
                )
            }
        },

        "Clean": {
            "severity": "Low",
            "recommendation": {
                "en": (
                    "No visible fault was detected. "
                    "Continue routine visual monitoring and maintenance."
                ),
                "te": (
                    "ఎలాంటి కనిపించే లోపం గుర్తించబడలేదు. "
                    "క్రమం తప్పకుండా ప్యానెల్‌ను పరిశీలిస్తూ "
                    "సాధారణ నిర్వహణ కొనసాగించండి."
                )
            }
        },

        "Dusty": {
            "severity": "Medium",
            "recommendation": {
                "en": (
                    "Dust accumulation is visible. Arrange cleaning "
                    "by trained maintenance personnel according to "
                    "the manufacturer's recommendations."
                ),
                "te": (
                    "ప్యానెల్‌పై దుమ్ము పేరుకుపోయింది. "
                    "తయారీదారు సూచనల ప్రకారం శిక్షణ పొందిన "
                    "నిర్వహణ సిబ్బందితో శుభ్రం చేయించండి."
                )
            }
        },

        "Electrical-damage": {
            "severity": "High",
            "recommendation": {
                "en": (
                    "Possible electrical damage was detected visually. "
                    "Keep away from the panel and contact a qualified "
                    "solar technician for inspection. Do not touch "
                    "the panel, connectors or wiring."
                ),
                "te": (
                    "విద్యుత్ సంబంధిత నష్టం ఉన్నట్లు కనిపిస్తోంది. "
                    "ప్యానెల్‌కు దూరంగా ఉండి, తనిఖీ కోసం అర్హత కలిగిన "
                    "సోలార్ టెక్నీషియన్‌ను సంప్రదించండి. "
                    "ప్యానెల్, కనెక్టర్లు లేదా వైర్లను తాకవద్దు."
                )
            }
        },

        "Physical-Damage": {
            "severity": "High",
            "recommendation": {
                "en": (
                    "Visible physical damage was detected. Keep people "
                    "away from the affected panel and contact a qualified "
                    "solar technician for inspection."
                ),
                "te": (
                    "ప్యానెల్‌కు భౌతిక నష్టం కనిపిస్తోంది. "
                    "దెబ్బతిన్న ప్యానెల్‌కు ఇతరులను దూరంగా ఉంచి, "
                    "తనిఖీ కోసం అర్హత కలిగిన సోలార్ టెక్నీషియన్‌ను సంప్రదించండి."
                )
            }
        },

        "Snow-Covered": {
            "severity": "Medium",
            "recommendation": {
                "en": (
                    "Snow coverage is visible. Arrange an assessment "
                    "by qualified maintenance personnel and follow "
                    "the manufacturer's guidance."
                ),
                "te": (
                    "ప్యానెల్‌పై మంచు కప్పుకొని ఉంది. "
                    "అర్హత కలిగిన నిర్వహణ సిబ్బందితో తనిఖీ చేయించి, "
                    "తయారీదారు సూచనలను అనుసరించండి."
                )
            }
        }
    }

    assessment = assessments.get(
        predicted_class,
        {
            "severity": "Unknown",
            "recommendation": {
                "en": (
                    "The detected condition is not recognized. "
                    "Arrange an inspection by a qualified technician."
                ),
                "te": (
                    "గుర్తించిన పరిస్థితిని గుర్తించలేకపోయాము. "
                    "అర్హత కలిగిన టెక్నీషియన్‌తో తనిఖీ చేయించండి."
                )
            }
        }
    )

    return {
        "severity": assessment["severity"],
        "recommendation": assessment["recommendation"].get(
            language,
            assessment["recommendation"]["en"]
        )
    }
