import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class DocumentLoaderExample {

    static class Document {
        String pageContent;
        Map<String, String> metadata = new HashMap<>();

        Document(String pageContent) {
            this.pageContent = pageContent;
        }
    }

    public static void main(String[] args) {
        Path rootPath = Paths.get("your/root/path");
        List<Document> documents = new ArrayList<>();

        try {
            Files.walk(rootPath).forEach(filePath -> {
                if (!Files.isRegularFile(filePath)) {
                    return;
                }

                String fileName = filePath.getFileName().toString().toLowerCase();
                if (!(fileName.endsWith(".md") || fileName.endsWith(".txt"))) {
                    return;
                }

                try {
                    String content = Files.readString(filePath, StandardCharsets.UTF_8);

                    List<Document> docs = new ArrayList<>();
                    docs.add(new Document(content));

                    String category = filePath.getParent().getFileName().toString();
                    String fullFileName = filePath.getFileName().toString();
                    String documentId = fullFileName.contains(".")
                            ? fullFileName.substring(0, fullFileName.lastIndexOf('.'))
                            : fullFileName;
                    String fileType = fullFileName.contains(".")
                            ? fullFileName.substring(fullFileName.lastIndexOf('.')).toLowerCase()
                            : "";

                    for (Document doc : docs) {
                        doc.metadata.put("file_name", fullFileName);
                        doc.metadata.put("file_type", fileType);
                        doc.metadata.put("source_path", filePath.toString());
                        doc.metadata.put("category", category);
                        doc.metadata.put("document_id", documentId);
                    }

                    documents.addAll(docs);

                    if (documents.size() == docs.size()) {
                        System.out.println("\n" + "=".repeat(60));
                        System.out.println("RAW FIRST DOCUMENT");
                        System.out.println("=".repeat(60));
                        System.out.println("METADATA: " + documents.get(0).metadata);
                        String bodyPreview = documents.get(0).pageContent.length() > 1000
                                ? documents.get(0).pageContent.substring(0, 1000)
                                : documents.get(0).pageContent;
                        System.out.println("BODY: " + bodyPreview);
                        System.out.println("=".repeat(60) + "\n");
                    }

                    System.out.println("✓ Loaded: " + filePath);

                } catch (Exception e) {
                    System.out.println("✗ Failed: " + filePath);
                    System.out.println("  Error: " + e.getMessage());
                }
            });
        } catch (IOException e) {
            System.out.println("Failed to walk directory: " + e.getMessage());
        }
    }
}