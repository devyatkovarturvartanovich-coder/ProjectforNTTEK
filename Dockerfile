FROM eclipse-temurin:21-jdk-alpine AS build
WORKDIR /build
COPY src/PaletteServer.java .
RUN javac -d classes PaletteServer.java

FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
COPY --from=build /build/classes ./classes
COPY --chmod=0644 app.html index.html styles.css ./
USER 10001:10001
EXPOSE 8080
CMD ["java", "-cp", "classes", "PaletteServer"]
