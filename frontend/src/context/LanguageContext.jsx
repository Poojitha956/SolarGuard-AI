
import {
  createContext,
  useContext,
  useEffect,
  useState
} from "react";

const LanguageContext = createContext();

const translations = {
  en: {
    brand: "SolarGuard",
    inspection: "AI INSPECTION",
    mainMenu: "MAIN MENU",
    dashboard: "Dashboard",
    uploadImage: "Upload Image",
    history: "Prediction History",
    aiSystem: "AI System",
    readyInspection: "Ready for inspection",

    navbarTitle: "Solar Panel Monitoring",
    navbarSubtitle: "AI-powered inspection dashboard",
    online: "System Online",

    welcomeLabel: "SOLAR PANEL MONITORING",
    welcomeTitle: "Welcome to SolarGuard AI",
    welcomeDescription: "Intelligent solar panel fault detection and inspection system.",

    aiModel: "AI Model",
    ready: "Ready",
    faultCategories: "Fault Categories",
    detectionClasses: "Detection classes",
    inspectionReports: "Inspection Reports",
    downloadableReports: "Downloadable reports",

    predictionOverview: "Prediction Overview",
    overallStatistics: "Overall statistics from all inspections.",
    loadingStatistics: "Loading dashboard statistics...",

    chartPanelCondition: "Panel Condition",
    chartPanelConditionDescription: "Clean panels compared with faulty panels",
    chartSeverityDistribution: "Severity Distribution",
    chartSeverityDescription: "Recorded low, medium and high severity cases",
    chartFaultDistribution: "Fault Category Distribution",
    chartFaultDescription: "Prediction count across all six panel categories",
    cleanPanelLabel: "Clean Panels",
    cleanCategory: "Clean",
    faultyPanelLabel: "Faulty Panels",
    predictionsLabel: "Predictions",
    birdDrop: "Bird-drop",
    dusty: "Dusty",
    electricalDamage: "Electrical Damage",
    physicalDamage: "Physical Damage",
    snowCovered: "Snow-Covered",

    totalPredictions: "Total Predictions",
    recordedInspections: "All recorded inspections",
    cleanPanels: "Clean Panels",
    predictedClean: "Predicted as clean",
    faultyPanels: "Faulty Panels",
    otherConditions: "Other detected conditions",
    highSeverity: "High Severity",
    qualifiedInspection: "Require qualified inspection",
    mediumSeverity: "Medium Severity",
    requireAttention: "Require attention",
    lowSeverity: "Low Severity",
    routineMonitoring: "Routine monitoring",

    quickActions: "Quick Actions",
    chooseAction: "Choose what you want to do.",
    uploadPanel: "Upload Panel Image",
    uploadDescription: "Upload a solar panel image and detect possible faults.",
    startInspection: "Start inspection",
    viewHistory: "View history",
    aiImageAnalysis: "AI Image Analysis",
    analysisDescription: "Get fault classification and Grad-CAM explanations.",
    startAnalysis: "Start analysis",
    smartInspection: "Smart Solar Panel Inspection",
    smartDescription: "SolarGuard AI uses deep learning to identify panel conditions, assess fault severity and provide maintenance recommendations.",

    uploadTitle: "Upload Solar Panel Image",
    uploadDescriptionPage: "Upload an image to detect solar panel faults using AI.",
    selectImage: "Select Your Solar Panel Image",
    supportedFormats: "Supported formats: JPG, JPEG, PNG. Maximum size: 10 MB.",
    chooseImage: "Click here to choose an image",
    selectFromComputer: "Select an image from your computer",
    selectedImage: "Selected Image",
    remove: "Remove",
    analyze: "Analyze Solar Panel",
    analyzing: "Analyzing Image...",
    analysisCompleted: "Analysis Completed",
    disclaimer: "AI-generated results are estimates and may not always be accurate. Please have suspected faults inspected by a qualified solar technician.",
    predictedCondition: "Predicted Condition",
    confidence: "Confidence",
    severity: "Severity",
    maintenance: "Maintenance Recommendation",
    gradcam: "Grad-CAM Explanation",
    gradcamDescription: "Highlights image regions that influenced the model's prediction. This is an approximate AI explanation, not proof of physical damage.",
    predictionId: "Prediction ID",

    historyTitle: "Prediction History",
    historyDescription: "View your previously analyzed solar panel images.",
    refresh: "Refresh",
    loadingHistory: "Loading prediction history...",
    tryAgain: "Try Again",
    noPredictions: "No Predictions Yet",
    noPredictionsDescription: "Upload a solar panel image to see your results here.",
    recentPredictions: "Recent Predictions",

    recentActivity: "Recent Activity",
    recentActivityDescription: "Your latest five solar panel inspections.",
    viewAllHistory: "View All History",
    loadingRecentActivity: "Loading recent inspections...",
    noRecentActivity: "No recent inspections yet.",
    confidenceLabel: "Confidence",

    downloadPDF: "Download PDF",
    downloading: "Downloading...",

    dateUnavailable: "Date unavailable",
    unknownCondition: "Unknown Condition",
    notAvailable: "Not available",

    low: "Low",
    medium: "Medium",
    high: "High",

    selectImageError: "Please select a JPG, JPEG or PNG image.",
    fileSizeError: "Image size must be less than 10 MB.",
    selectSolarImage: "Please select a solar panel image first.",
    predictionFailed: "Prediction failed.",
    connectionError: "Unable to connect to the Flask server. Please check that your backend is running.",
    statisticsError: "Unable to load dashboard statistics.",
    statisticsFailed: "Could not retrieve statistics.",
    historyError: "Unable to load prediction history. Please check your backend connection and try again.",
    pdfError: "Unable to download the PDF report. Please try again.",
    invalidPDF: "The server did not return a valid PDF."
  },

  te: {
    brand: "సోలార్‌గార్డ్",
    inspection: "AI తనిఖీ",
    mainMenu: "ప్రధాన మెనూ",
    dashboard: "డాష్‌బోర్డ్",
    uploadImage: "చిత్రాన్ని అప్‌లోడ్ చేయండి",
    history: "అంచనాల చరిత్ర",
    aiSystem: "AI వ్యవస్థ",
    readyInspection: "తనిఖీకి సిద్ధంగా ఉంది",

    navbarTitle: "సోలార్ ప్యానెల్ పర్యవేక్షణ",
    navbarSubtitle: "AI ఆధారిత తనిఖీ డాష్‌బోర్డ్",
    online: "వ్యవస్థ ఆన్‌లైన్‌లో ఉంది",

    welcomeLabel: "సోలార్ ప్యానెల్ పర్యవేక్షణ",
    welcomeTitle: "SolarGuard AIకి స్వాగతం",
    welcomeDescription: "సోలార్ ప్యానెల్ లోపాలను గుర్తించే తెలివైన తనిఖీ వ్యవస్థ.",

    aiModel: "AI మోడల్",
    ready: "సిద్ధంగా ఉంది",
    faultCategories: "లోపాల విభాగాలు",
    detectionClasses: "గుర్తింపు తరగతులు",
    inspectionReports: "తనిఖీ నివేదికలు",
    downloadableReports: "డౌన్‌లోడ్ చేయగల నివేదికలు",

    predictionOverview: "అంచనాల వివరాలు",
    overallStatistics: "అన్ని తనిఖీల మొత్తం గణాంకాలు.",
    loadingStatistics: "డాష్‌బోర్డ్ గణాంకాలు లోడ్ అవుతున్నాయి...",

    chartPanelCondition: "ప్యానెల్ పరిస్థితి",
    chartPanelConditionDescription: "శుభ్రమైన మరియు లోపాలున్న ప్యానెల్ల పోలిక",
    chartSeverityDistribution: "తీవ్రత పంపిణీ",
    chartSeverityDescription: "తక్కువ, మధ్యస్థ మరియు అధిక తీవ్రత కేసులు",
    chartFaultDistribution: "లోపాల వర్గాల పంపిణీ",
    chartFaultDescription: "ఆరు ప్యానెల్ వర్గాల అంచనాల సంఖ్య",
    cleanPanelLabel: "శుభ్రమైన ప్యానెల్లు",
    cleanCategory: "శుభ్రం",
    faultyPanelLabel: "లోపాలున్న ప్యానెల్లు",
    predictionsLabel: "అంచనాలు",
    birdDrop: "పక్షి విసర్జన",
    dusty: "దుమ్ము",
    electricalDamage: "విద్యుత్ నష్టం",
    physicalDamage: "భౌతిక నష్టం",
    snowCovered: "మంచుతో కప్పబడినవి",

    totalPredictions: "మొత్తం అంచనాలు",
    recordedInspections: "నమోదైన అన్ని తనిఖీలు",
    cleanPanels: "శుభ్రమైన ప్యానెల్లు",
    predictedClean: "శుభ్రంగా గుర్తించబడింది",
    faultyPanels: "లోపాలున్న ప్యానెల్లు",
    otherConditions: "గుర్తించిన ఇతర పరిస్థితులు",
    highSeverity: "అధిక తీవ్రత",
    qualifiedInspection: "నిపుణుల తనిఖీ అవసరం",
    mediumSeverity: "మధ్యస్థ తీవ్రత",
    requireAttention: "శ్రద్ధ అవసరం",
    lowSeverity: "తక్కువ తీవ్రత",
    routineMonitoring: "సాధారణ పర్యవేక్షణ",

    quickActions: "త్వరిత చర్యలు",
    chooseAction: "మీరు చేయాలనుకున్న పనిని ఎంచుకోండి.",
    uploadPanel: "ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేయండి",
    uploadDescription: "సోలార్ ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేసి లోపాలను గుర్తించండి.",
    startInspection: "తనిఖీ ప్రారంభించండి",
    viewHistory: "చరిత్రను చూడండి",
    aiImageAnalysis: "AI చిత్ర విశ్లేషణ",
    analysisDescription: "లోపాల గుర్తింపు మరియు Grad-CAM వివరణలను పొందండి.",
    startAnalysis: "విశ్లేషణ ప్రారంభించండి",
    smartInspection: "స్మార్ట్ సోలార్ ప్యానెల్ తనిఖీ",
    smartDescription: "SolarGuard AI డీప్ లెర్నింగ్ ద్వారా ప్యానెల్ పరిస్థితులను గుర్తించి, లోపాల తీవ్రతను అంచనా వేసి, నిర్వహణ సూచనలను అందిస్తుంది.",

    uploadTitle: "సోలార్ ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేయండి",
    uploadDescriptionPage: "AI సహాయంతో సోలార్ ప్యానెల్ లోపాలను గుర్తించడానికి చిత్రాన్ని అప్‌లోడ్ చేయండి.",
    selectImage: "మీ సోలార్ ప్యానెల్ చిత్రాన్ని ఎంచుకోండి",
    supportedFormats: "మద్దతు ఉన్న ఫార్మాట్‌లు: JPG, JPEG, PNG. గరిష్ఠ పరిమాణం: 10 MB.",
    chooseImage: "చిత్రాన్ని ఎంచుకోవడానికి ఇక్కడ క్లిక్ చేయండి",
    selectFromComputer: "మీ కంప్యూటర్ నుండి చిత్రాన్ని ఎంచుకోండి",
    selectedImage: "ఎంచుకున్న చిత్రం",
    remove: "తొలగించండి",
    analyze: "సోలార్ ప్యానెల్‌ను విశ్లేషించండి",
    analyzing: "చిత్రం విశ్లేషించబడుతోంది...",
    analysisCompleted: "విశ్లేషణ పూర్తయింది",
    disclaimer: "AI రూపొందించిన ఫలితాలు అంచనాలు మాత్రమే; అవి ఎల్లప్పుడూ ఖచ్చితంగా ఉండకపోవచ్చు. అనుమానాస్పద లోపాలను అర్హత కలిగిన సోలార్ టెక్నీషియన్‌తో తనిఖీ చేయించండి.",
    predictedCondition: "అంచనా వేసిన పరిస్థితి",
    confidence: "నమ్మక స్థాయి",
    severity: "తీవ్రత",
    maintenance: "నిర్వహణ సూచన",
    gradcam: "Grad-CAM వివరణ",
    gradcamDescription: "మోడల్ అంచనాను ప్రభావితం చేసిన చిత్రంలోని ప్రాంతాలను చూపిస్తుంది. ఇది AI ఆధారిత సుమారు వివరణ మాత్రమే; భౌతిక నష్టానికి రుజువు కాదు.",
    predictionId: "అంచనా ID",

    historyTitle: "అంచనాల చరిత్ర",
    historyDescription: "గతంలో విశ్లేషించిన సోలార్ ప్యానెల్ చిత్రాలను చూడండి.",
    refresh: "రిఫ్రెష్ చేయండి",
    loadingHistory: "అంచనాల చరిత్ర లోడ్ అవుతోంది...",
    tryAgain: "మళ్లీ ప్రయత్నించండి",
    noPredictions: "ఇంకా అంచనాలు లేవు",
    noPredictionsDescription: "ఫలితాలను చూడటానికి సోలార్ ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేయండి.",
    recentPredictions: "ఇటీవలి అంచనాలు",

    recentActivity: "ఇటీవలి తనిఖీలు",
    recentActivityDescription: "మీ తాజా ఐదు సోలార్ ప్యానెల్ తనిఖీలు.",
    viewAllHistory: "పూర్తి చరిత్రను చూడండి",
    loadingRecentActivity: "ఇటీవలి తనిఖీలు లోడ్ అవుతున్నాయి...",
    noRecentActivity: "ఇంకా ఇటీవలి తనిఖీలు లేవు.",
    confidenceLabel: "నమ్మక స్థాయి",

    downloadPDF: "PDF డౌన్‌లోడ్ చేయండి",
    downloading: "డౌన్‌లోడ్ అవుతోంది...",

    dateUnavailable: "తేదీ అందుబాటులో లేదు",
    unknownCondition: "తెలియని పరిస్థితి",
    notAvailable: "అందుబాటులో లేదు",

    low: "తక్కువ",
    medium: "మధ్యస్థం",
    high: "అధిక",

    selectImageError: "దయచేసి JPG, JPEG లేదా PNG చిత్రాన్ని ఎంచుకోండి.",
    fileSizeError: "చిత్ర పరిమాణం 10 MB కంటే తక్కువగా ఉండాలి.",
    selectSolarImage: "దయచేసి ముందుగా సోలార్ ప్యానెల్ చిత్రాన్ని ఎంచుకోండి.",
    predictionFailed: "అంచనా వేయడం విఫలమైంది.",
    connectionError: "Flask సర్వర్‌కు కనెక్ట్ కాలేకపోయింది. Backend నడుస్తుందో లేదో తనిఖీ చేయండి.",
    statisticsError: "డాష్‌బోర్డ్ గణాంకాలను లోడ్ చేయడం సాధ్యం కాలేదు.",
    statisticsFailed: "గణాంకాలను పొందలేకపోయాము.",
    historyError: "అంచనాల చరిత్రను లోడ్ చేయలేకపోయాము. Backend కనెక్షన్‌ను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
    pdfError: "PDF నివేదికను డౌన్‌లోడ్ చేయలేకపోయాము. మళ్లీ ప్రయత్నించండి.",
    invalidPDF: "సర్వర్ సరైన PDF ఫైల్‌ను అందించలేదు."
  }
};

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(() => {
    return localStorage.getItem("solarguard-language") || "en";
  });

  useEffect(() => {
    localStorage.setItem("solarguard-language", language);
  }, [language]);

  const t = (key) => {
    return translations[language]?.[key] || translations.en[key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
