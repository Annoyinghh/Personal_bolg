package com.blog.util;

import org.jsoup.Jsoup;
import org.jsoup.nodes.Document.OutputSettings;
import org.jsoup.safety.Safelist;

public class HtmlSanitizer {

    private static final Safelist WHITELIST = Safelist.relaxed()
            .addTags("span", "div", "p", "br")
            .addAttributes("span", "style")
            .addProtocols("a", "href", "http", "https", "mailto")
            .addProtocols("img", "src", "http", "https");

    private static final OutputSettings OUTPUT_SETTINGS = new OutputSettings()
            .prettyPrint(false);

    public static String sanitize(String html) {
        if (html == null || html.trim().isEmpty()) {
            return "";
        }
        return Jsoup.clean(html, "", WHITELIST, OUTPUT_SETTINGS);
    }
} 