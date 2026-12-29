FROM eclipse-temurin:8-jre
WORKDIR /opt/litemall
COPY litemall.jar /opt/litemall/litemall.jar
EXPOSE 8080
ENTRYPOINT ["java", "-Xms512m", "-Xmx1024m", "-Dfile.encoding=UTF-8", "-jar", "/opt/litemall/litemall.jar"]
